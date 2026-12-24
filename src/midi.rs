//! Laulu MIDI-tiedostosta: sävelet ja sanat (`.mid` ja `.kar`).
//!
//! Sanat luetaan lyric-tapahtumista (meta 05). Jos niitä ei ole, luetaan tekstitapahtumat
//! (meta 01) kuten `.kar`-tiedostoissa. Jokainen raita, jolla on sanat, on oma laulajansa.
//! Jos sanaraidalla ei ole nuotteja (`.kar`), melodia on se raita, jonka nuotit alkavat
//! useimmin tavujen kohdalla.
//!
//! Sanarajat tunnistetaan tavuviivoista (`Di-`, `es`) tai välilyönneistä (`" di"`, `"es"` tai
//! `"di"`, `"es "`), ja `/` ja `\` aloittavat uuden rivin. Nuotti ilman tavua jatkaa edellisen
//! tavun vokaalia. Laulajan asetukset voi antaa raidan tekstitapahtumassa:
//! `kuiskaaja: voice=luuranko formant=1.3 breath=0.6 speed=1.6 gain=-2 detune=7 delay=11 pan=-0.4 tension=0.3 even=1`.
//! `even` tuo säkeen tavut samalle tasolle ja pehmentää s:t; kuorossa se on oletuksena päällä,
//! koska yhtä aikaa osuvat tavut ja s:t erottuisivat muuten iskuina.

use crate::phonemes::is_vowel;
use crate::{check_rate, loudness, render_song, Note, Prosody, Voice, TARGET_LUFS};

/// Laulettava nuotti ajoitettuna sekunteina.
#[derive(Debug, Clone, PartialEq)]
pub struct SungNote {
    /// Tavu; välilyönti alussa aloittaa sanan (ks. [`Note::text`]).
    pub text: String,
    /// MIDI-nuotti.
    pub pitch: f32,
    pub start: f32,
    pub dur: f32,
    /// Iskuvoima 1..127.
    pub velocity: u8,
}

/// Yksi laulaja: nuotit ja tiedostossa annetut asetukset.
#[derive(Debug, Clone, PartialEq)]
pub struct Singer {
    /// Raidan nimi (voi olla tyhjä).
    pub name: String,
    /// Raita (0 = tiedoston ensimmäinen) ja kanava (0..15), joilta sävelet ovat: säestäjä voi vaientaa ne.
    pub track: usize,
    pub channel: u8,
    pub notes: Vec<SungNote>,
    /// Ääni, jos tiedosto antaa sen.
    pub voice: Option<Voice>,
    /// Kertoimet äänen omiin arvoihin.
    pub formant: f32,
    pub breath: f32,
    pub speed: f32,
    pub gain_db: f32,
    pub detune_cents: f32,
    pub delay_ms: f32,
    /// Paikka: -1 vasen … 1 oikea. [`Singer::render`] on mono, joten miksaaja käyttää tätä.
    pub pan: f32,
    /// Lisätään prosodian kireyteen.
    pub tension: f32,
    /// Tasataanko säkeen tavut ja s:t.
    pub even: bool,
}

/// Tiedoston laulajat ja huomautukset kohdista, joita ei voitu laulaa sellaisenaan.
#[derive(Debug, Clone, PartialEq)]
pub struct MidiSong {
    pub singers: Vec<Singer>,
    pub warnings: Vec<String>,
}

/// Konsonanttien nopeus laulussa, ellei tiedosto anna `speed`-arvoa: tiheätkin tavut mahtuvat.
const SONG_SPEED: f32 = 1.3;
/// Tätä pidempi tauko (s) katkaisee säkeen.
const PHRASE_GAP_S: f32 = 0.12;
/// Säe katkeaa sanan alussa, kun siinä on näin monta tavua: jokainen säe renderöidään omalle
/// paikalleen, joten ajoitus ei liu'u pitkässäkään laulussa.
const PHRASE_NOTES: usize = 8;
/// Säkeen viimeinen tavu soi nuotin yli tämän verran (s).
const TAIL_S: f32 = 0.1;
/// Iskuvoima, jolla laulaja laulaa perustasollaan.
const NOMINAL_VELOCITY: f32 = 96.0;

impl MidiSong {
    /// Lukee MIDI- tai `.kar`-tiedoston sisällön. Virhe kertoo syyn suomeksi.
    pub fn parse(data: &[u8]) -> Result<MidiSong, String> {
        let smf = Smf::parse(data)?;
        let mut warnings = Vec::new();
        let kind = if smf.tracks.iter().any(|t| t.texts.iter().any(|x| x.1 == LYRIC)) { LYRIC } else { TEXT };
        let near = (smf.per_quarter / 8).max(1);
        let mut singers: Vec<Singer> = Vec::new();
        let mut even: Vec<Option<bool>> = Vec::new();
        let mut taken = Vec::new();
        for (k, t) in smf.tracks.iter().enumerate() {
            let raw: Vec<(u64, &str)> = t
                .texts
                .iter()
                .filter(|x| x.1 == kind && !(kind == TEXT && (x.2.starts_with('@') || setting(&x.2).is_some())))
                .map(|x| (x.0, x.2.as_str()))
                .collect();
            let (syl, doubled) = syllables(&raw);
            if syl.is_empty() {
                continue;
            }
            // melodia: saman raidan nuotit, muuten koko tiedoston parhaiten osuva raita ja kanava
            let own = smf.parts.iter().any(|p| p.track == k);
            let best = smf
                .parts
                .iter()
                .enumerate()
                .filter(|(i, p)| !own && !taken.contains(i) || own && p.track == k)
                .map(|(i, p)| (syl.iter().filter(|s| p.nearest(s.tick, near).is_some()).count(), i))
                .max_by_key(|&(hits, i)| (hits, std::cmp::Reverse(i)));
            // tekstitapahtumat voivat olla muutakin kuin sanoja (nimiä, kommentteja)
            let Some((hits, i)) = best.filter(|b| b.0 * 2 >= syl.len() && b.0 > 0) else {
                if kind == LYRIC {
                    warnings.push(format!("raita {}: sanoille ei löytynyt nuotteja", k + 1));
                }
                continue;
            };
            taken.push(i);
            let part = &smf.parts[i];
            let name = if t.name.is_empty() || !own { smf.tracks[part.track].name.clone() } else { t.name.clone() };
            let label = if name.is_empty() { format!("raita {}", part.track + 1) } else { name.clone() };
            if hits < syl.len() {
                warnings.push(format!("{label}: {} tavua ei osunut nuotin alkuun", syl.len() - hits));
            }
            if doubled > 0 {
                warnings.push(format!("{label}: samalla nuotilla monta tavua, lauletaan ensimmäinen säkeistö"));
            }
            let (notes, dropped) = part.melody(near);
            if dropped > 0 {
                warnings.push(format!("{label}: {dropped} sointusäveltä pois, lauletaan ylin ääni"));
            }
            let mut s = Singer {
                name,
                track: part.track,
                channel: part.channel,
                notes: set_text(&notes, &syl, near, &smf),
                voice: None,
                formant: 1.0,
                breath: 1.0,
                speed: SONG_SPEED,
                gain_db: 0.0,
                detune_cents: 0.0,
                delay_ms: 0.0,
                pan: 0.0,
                tension: 0.0,
                even: false,
            };
            let mut chosen = None;
            let own_texts = t.texts.iter().chain(if own { &[][..] } else { &smf.tracks[part.track].texts[..] });
            for line in own_texts.filter_map(|x| setting(&x.2)) {
                chosen = s.configure(line).map_err(|e| format!("{label}: {e}"))?.or(chosen);
            }
            singers.push(s);
            even.push(chosen);
        }
        let choir = singers.len() > 1;
        for (s, e) in singers.iter_mut().zip(even) {
            s.even = e.unwrap_or(choir);
        }
        if singers.is_empty() {
            return Err("tiedostossa ei ole laulettavia sanoja (lyric-tapahtumia tai .kar-tekstiä)".into());
        }
        Ok(MidiSong { singers, warnings })
    }

    /// Renderöi kaikki laulajat yhteen (mono, [`TARGET_LUFS`]). Laulaja, jolle tiedosto ei anna ääntä,
    /// saa äänen listasta `voices` järjestyksessä (kiertäen); tyhjä lista = oletusääni.
    ///
    /// # Panics
    /// Jos `sample_rate` ei ole tuetulla välillä.
    pub fn render(&self, voices: &[Voice], prosody: Prosody, sample_rate: u32) -> Vec<f32> {
        let mut out: Vec<f32> = Vec::new();
        let mut free = voices.iter().cycle();
        for s in &self.singers {
            let voice = s.voice.or_else(|| free.next().copied()).unwrap_or_default();
            let x = s.render(&voice, prosody, sample_rate);
            if x.len() > out.len() {
                out.resize(x.len(), 0.0);
            }
            for (o, y) in out.iter_mut().zip(&x) {
                *o += y;
            }
        }
        loudness::normalize(&mut out, sample_rate, TARGET_LUFS);
        out
    }
}

impl Singer {
    /// Renderöi laulajan yksin. Näyte 0 on tiedoston alku, joten laulajat ja säestys voi
    /// laskea yhteen sellaisinaan.
    ///
    /// # Panics
    /// Jos `sample_rate` ei ole tuetulla välillä.
    pub fn render(&self, voice: &Voice, prosody: Prosody, sample_rate: u32) -> Vec<f32> {
        check_rate(sample_rate);
        let mut out: Vec<f32> = Vec::new();
        for k in 0..self.phrase_starts().len() {
            let (at, x) = self.render_phrase(k, voice, prosody, sample_rate);
            add_at(&mut out, at, &x);
        }
        out
    }

    /// Säkeiden alkuhetket sekunteina (ensimmäiset konsonantit mukaan lukien), nousevassa
    /// järjestyksessä. Ks. [`Singer::render_phrase`].
    pub fn phrase_starts(&self) -> Vec<f32> {
        self.phrases().iter().map(|q| self.phrase_start(q)).collect()
    }

    fn phrase_start(&self, q: &[SungNote]) -> f32 {
        q[0].start + self.delay_ms / 1000.0 - crate::song::SONG_LEAD_IN_S
    }

    /// Renderöi säkeen `k` ja kertoo, mistä näytteestä se alkaa (voi olla negatiivinen). Pitkän
    /// laulun voi näin laulaa sitä mukaa kuin sitä soitetaan: säkeet summataan paikoilleen.
    ///
    /// # Panics
    /// Jos säettä ei ole tai `sample_rate` ei ole tuetulla välillä.
    pub fn render_phrase(&self, k: usize, voice: &Voice, prosody: Prosody, sample_rate: u32) -> (i64, Vec<f32>) {
        let mut v = *voice;
        v.fscale *= self.formant;
        v.breath = (v.breath * self.breath).clamp(0.0, 1.0);
        v.speed *= self.speed;
        let prosody = Prosody { tension: prosody.tension + self.tension, ..prosody };
        let phrases = self.phrases();
        let q = phrases[k];
        let last = &q[q.len() - 1];
        let next = phrases.get(k + 1).map_or(f32::INFINITY, |n| n[0].start);
        // hännän verran lyhyempi, jos laulaja jatkaa heti: muuten hän laulaisi itsensä päälle
        let over = (last.start + last.dur + TAIL_S - next).clamp(0.0, TAIL_S);
        let notes: Vec<Note> = q
            .iter()
            .enumerate()
            .map(|(i, n)| {
                let end = q.get(i + 1).map_or(last.start + last.dur - over, |m| m.start);
                Note {
                    text: &n.text,
                    pitch: Some(n.pitch + self.detune_cents / 100.0),
                    beats: (end - n.start).max(0.05),
                    prosody,
                }
            })
            .collect();
        let mut x = render_song(&notes, 60.0, &v, sample_rate);
        if self.even {
            crate::even::level(&mut x, sample_rate);
            if !v.whisper {
                crate::even::soften_s(&mut x, sample_rate);
            }
        }
        let vel = q.iter().map(|n| n.velocity as f32).sum::<f32>() / q.len() as f32;
        let gain = 10f32.powf(self.gain_db / 20.0) * vel / NOMINAL_VELOCITY;
        x.iter_mut().for_each(|y| *y *= gain);
        ((self.phrase_start(q) * sample_rate as f32) as i64, x)
    }

    fn phrases(&self) -> Vec<&[SungNote]> {
        let n = &self.notes;
        let mut out = Vec::new();
        let mut a = 0;
        for i in 1..n.len() {
            let gap = n[i].start - (n[i - 1].start + n[i - 1].dur);
            if gap > PHRASE_GAP_S || (i - a >= PHRASE_NOTES && n[i].text.starts_with(' ')) {
                out.push(&n[a..i]);
                a = i;
            }
        }
        if a < n.len() {
            out.push(&n[a..]);
        }
        out
    }

    /// Asetusrivi `avain=arvo …` (suomeksi tai englanniksi). Palauttaa tasauksen, jos rivi antaa sen.
    fn configure(&mut self, line: &str) -> Result<Option<bool>, String> {
        let mut even = None;
        for item in line.split_whitespace() {
            let (k, val) = item.split_once('=').ok_or_else(|| format!("asetuksen pitää olla avain=arvo, oli '{item}'"))?;
            if matches!(k, "voice" | "ääni") {
                self.voice = Some(Voice::by_name(val).ok_or_else(|| format!("tuntematon ääni '{val}'"))?);
                continue;
            }
            let x: f32 = val.parse().ok().filter(|x: &f32| x.is_finite()).ok_or_else(|| format!("'{k}' tarvitsee luvun, oli '{val}'"))?;
            match k {
                "formant" | "väylä" => self.formant = x.clamp(0.5, 2.0),
                "breath" | "henkäys" => self.breath = x.clamp(0.0, 10.0),
                "speed" | "nopeus" => self.speed = x.clamp(0.25, 4.0),
                "gain" | "taso" => self.gain_db = x.clamp(-60.0, 24.0),
                "detune" | "vire" => self.detune_cents = x.clamp(-1200.0, 1200.0),
                "delay" | "viive" => self.delay_ms = x.clamp(0.0, 1000.0),
                "pan" | "paikka" => self.pan = x.clamp(-1.0, 1.0),
                "tension" | "kireys" => self.tension = x.clamp(-1.0, 1.0),
                "even" | "tasaa" => even = Some(x != 0.0),
                _ => return Err(format!("tuntematon asetus '{k}'")),
            }
        }
        Ok(even)
    }
}

/// Summaa näytteet `x` kohtaan `at`; ennen alkua olevat jäävät pois.
fn add_at(out: &mut Vec<f32>, at: i64, x: &[f32]) {
    let end = (at + x.len() as i64).max(0) as usize;
    if end > out.len() {
        out.resize(end, 0.0);
    }
    for (i, y) in x.iter().enumerate() {
        if let Ok(j) = usize::try_from(at + i as i64) {
            out[j] += y;
        }
    }
}

/// `kuiskaaja: …` -tekstitapahtuman asetukset.
fn setting(text: &str) -> Option<&str> {
    text.trim().strip_prefix("kuiskaaja:")
}

// ---- sanat

#[derive(Debug, PartialEq)]
struct Syllable {
    tick: u64,
    word: bool,
    text: String,
}

/// Siistii tavut ja päättelee sanarajat. Palauttaa myös saman hetken ylimääräisten tavujen määrän.
fn syllables(raw: &[(u64, &str)]) -> (Vec<Syllable>, usize) {
    let edge = |c: char| c.is_whitespace() || matches!(c, '/' | '\\');
    let hyphens = raw.iter().any(|(_, s)| {
        let s = s.trim_matches(edge);
        s.chars().count() > 1 && (s.ends_with('-') || s.starts_with('-'))
    });
    let spaces = raw.iter().any(|(_, s)| s.starts_with(edge) || s.ends_with(edge));
    let (mut out, mut doubled): (Vec<Syllable>, usize) = (Vec::new(), 0);
    let mut open = false; // edellinen tavu jatkuu samassa sanassa
    for &(tick, s) in raw {
        let core = s.trim_matches(edge);
        let text: String = core
            .chars()
            .filter(|c| c.is_alphanumeric() || *c == ' ')
            .collect::<String>()
            .trim()
            .to_lowercase();
        if text.is_empty() {
            open &= !(spaces && !hyphens && !s.is_empty() && s.chars().all(edge));
            continue; // pelkkä jatkoviiva tai rivinvaihto: nuotti jatkaa edellistä vokaalia
        }
        if out.last().is_some_and(|p: &Syllable| p.tick == tick) {
            doubled += 1;
            continue;
        }
        let word = if hyphens { !open && !core.starts_with('-') } else { !spaces || !open || s.starts_with(edge) };
        open = if hyphens { core.ends_with('-') } else { !s.ends_with(edge) };
        out.push(Syllable { tick, word: word || out.is_empty(), text });
    }
    (out, doubled)
}

fn vowel(c: char) -> bool {
    matches!(c, 'å' | 'é' | 'è' | 'á' | 'à' | 'í' | 'ó' | 'ú' | 'ü') || c.is_ascii() && is_vowel(c as u8) || matches!(c, 'ä' | 'ö' | 'y')
}

/// Tavu jaettuna: alku viimeiseen vokaaliin asti, viimeinen vokaali ja loppukonsonantit.
fn split(s: &str) -> Option<(&str, char, &str)> {
    let (i, c) = s.char_indices().rev().find(|&(_, c)| vowel(c))?;
    let j = i + c.len_utf8();
    Some((&s[..j], c, &s[j..]))
}

/// Jakaa tavut nuoteille. Venyvän tavun loppukonsonantit siirtyvät viimeiselle nuotille.
fn set_text(notes: &[RawNote], syl: &[Syllable], near: u64, smf: &Smf) -> Vec<SungNote> {
    let mut text: Vec<Option<&Syllable>> = vec![None; notes.len()];
    for s in syl {
        let hit = notes.iter().enumerate().filter(|(_, n)| n.on.abs_diff(s.tick) <= near).min_by_key(|(_, n)| n.on.abs_diff(s.tick));
        if let Some((i, _)) = hit {
            text[i].get_or_insert(s);
        }
    }
    let mut out: Vec<SungNote> = Vec::with_capacity(notes.len());
    let mut held = 'a';
    let mut i = 0;
    while i < notes.len() {
        // tavun nuotit: i..j
        let j = (i + 1..notes.len()).find(|&k| text[k].is_some()).unwrap_or(notes.len());
        let joined = i > 0 && text[i].is_some_and(|s| !s.word);
        let whole = match text[i] {
            Some(s) if joined && split(&s.text).is_none() => format!("{held}{}", s.text), // pelkkä konsonantti
            Some(s) => s.text.clone(),
            None => held.to_string(),
        };
        let (head, v, coda) = split(&whole).unwrap_or((&whole, held, ""));
        held = v;
        let space = if joined || (text[i].is_none() && i > 0) { "" } else { " " };
        for (k, n) in notes.iter().enumerate().take(j).skip(i) {
            let mut t = if k == i { format!("{space}{head}") } else { v.to_string() };
            if k + 1 == j {
                t.push_str(coda);
            }
            let start = smf.seconds(n.on);
            out.push(SungNote { text: t, pitch: n.key as f32, start, dur: (smf.seconds(n.off) - start).max(0.0), velocity: n.vel });
        }
        i = j;
    }
    out
}

// ---- tiedosto

const TEXT: u8 = 1;
const LYRIC: u8 = 5;

#[derive(Debug, Clone, Copy, PartialEq)]
struct RawNote {
    on: u64,
    off: u64,
    key: u8,
    vel: u8,
}

/// Yhden raidan yhden kanavan nuotit alkamisjärjestyksessä.
struct Part {
    track: usize,
    channel: u8,
    notes: Vec<RawNote>,
}

impl Part {
    fn nearest(&self, tick: u64, near: u64) -> Option<usize> {
        let i = self.notes.partition_point(|n| n.on + near < tick);
        self.notes.get(i).filter(|n| n.on <= tick + near).map(|_| i)
    }

    /// Yksiääninen melodia: soinnusta ylin sävel, ja edellinen nuotti loppuu seuraavan alkuun.
    fn melody(&self, near: u64) -> (Vec<RawNote>, usize) {
        let mut out: Vec<RawNote> = Vec::with_capacity(self.notes.len());
        let mut dropped = 0;
        for &n in &self.notes {
            match out.last_mut() {
                Some(p) if n.on - p.on < near.min(p.off - p.on) / 2 + 1 => {
                    dropped += 1;
                    if n.key > p.key {
                        *p = RawNote { on: p.on, ..n };
                    }
                    continue;
                }
                Some(p) => p.off = p.off.min(n.on),
                None => {}
            }
            out.push(n);
        }
        (out, dropped)
    }
}

#[derive(Default)]
struct Track {
    name: String,
    /// (tick, laji, teksti)
    texts: Vec<(u64, u8, String)>,
}

struct Smf {
    per_quarter: u64,
    /// (tick, sekunnit siihen asti, sekunteja tickiä kohti)
    tempo: Vec<(u64, f64, f64)>,
    tracks: Vec<Track>,
    parts: Vec<Part>,
}

/// UTF-8, tai jos se ei kelpaa, Latin-1 (vanhat `.kar`-tiedostot).
fn decode(b: &[u8]) -> String {
    match std::str::from_utf8(b) {
        Ok(s) => s.to_string(),
        Err(_) => b.iter().map(|&c| c as char).collect(),
    }
}

/// Tavulukija, joka ei koskaan lue lohkon yli.
struct Reader<'a> {
    b: &'a [u8],
    i: usize,
}

impl<'a> Reader<'a> {
    fn u8(&mut self) -> Result<u8, String> {
        let c = *self.b.get(self.i).ok_or("MIDI-raita loppuu kesken")?;
        self.i += 1;
        Ok(c)
    }

    fn take(&mut self, n: usize) -> Result<&'a [u8], String> {
        let end = self.i.checked_add(n).filter(|&e| e <= self.b.len()).ok_or("MIDI-raita loppuu kesken")?;
        let s = &self.b[self.i..end];
        self.i = end;
        Ok(s)
    }

    fn vlq(&mut self) -> Result<u32, String> {
        let mut v = 0;
        for _ in 0..4 {
            let c = self.u8()?;
            v = v << 7 | (c & 0x7F) as u32;
            if c & 0x80 == 0 {
                return Ok(v);
            }
        }
        Err("MIDI-tiedostossa on liian pitkä luku".into())
    }
}

impl Smf {
    fn parse(data: &[u8]) -> Result<Smf, String> {
        let mut r = Reader { b: data, i: 0 };
        let head = r.take(14).map_err(|_| "ei ole MIDI-tiedosto")?;
        if &head[..4] != b"MThd" {
            return Err("ei ole MIDI-tiedosto".into());
        }
        let word = |i: usize| u16::from_be_bytes([head[i], head[i + 1]]);
        let len = u32::from_be_bytes([head[4], head[5], head[6], head[7]]) as usize;
        if word(8) > 1 {
            return Err(format!("MIDI-tyyppiä {} ei tueta (0 ja 1 käyvät)", word(8)));
        }
        r.take(len.saturating_sub(6))?;
        let div = word(12);
        // SMPTE: kiinteä määrä tickejä sekunnissa; neljäsosa on silloin nimellinen puoli sekuntia
        let smpte = (div & 0x8000 != 0).then(|| (256 - (div >> 8) as u64) * (div & 0xFF) as u64);
        let per_quarter = smpte.map_or(div as u64, |t| t / 2);
        if per_quarter == 0 {
            return Err("MIDI-tiedoston aikajako on nolla".into());
        }
        let mut s = Smf { per_quarter, tempo: Vec::new(), tracks: Vec::new(), parts: Vec::new() };
        let mut tempi: Vec<(u64, u32)> = Vec::new();
        while r.i < data.len() {
            let Ok(h) = r.take(8) else { break };
            let n = u32::from_be_bytes([h[4], h[5], h[6], h[7]]) as usize;
            let body = r.take(n)?;
            if &h[..4] == b"MTrk" {
                s.track(body, &mut tempi)?;
            }
        }
        if smpte.is_some() {
            tempi.clear();
        }
        tempi.sort_by_key(|t| t.0);
        let rate = |us: u32| us as f64 / 1e6 / per_quarter as f64;
        s.tempo.push((0, 0.0, rate(500_000)));
        for (tick, us) in tempi {
            let (t0, s0, r0) = s.tempo[s.tempo.len() - 1];
            s.tempo.push((tick, s0 + (tick - t0) as f64 * r0, rate(us)));
        }
        Ok(s)
    }

    fn seconds(&self, tick: u64) -> f32 {
        let i = self.tempo.partition_point(|t| t.0 <= tick).max(1) - 1;
        let (t0, s0, r) = self.tempo[i];
        (s0 + (tick - t0) as f64 * r) as f32
    }

    fn track(&mut self, body: &[u8], tempi: &mut Vec<(u64, u32)>) -> Result<(), String> {
        let k = self.tracks.len();
        let mut t = Track::default();
        let mut parts: Vec<Part> = Vec::new();
        let mut sounding: Vec<(u8, RawNote)> = Vec::new();
        let mut r = Reader { b: body, i: 0 };
        let (mut tick, mut status) = (0u64, 0u8);
        let mut store = |ch: u8, n: RawNote| {
            let p = match parts.iter().position(|p| p.channel == ch) {
                Some(i) => i,
                None => {
                    parts.push(Part { track: k, channel: ch, notes: Vec::new() });
                    parts.len() - 1
                }
            };
            parts[p].notes.push(n);
        };
        while r.i < body.len() {
            tick += r.vlq()? as u64;
            let mut c = r.u8()?;
            match c {
                0xFF => {
                    let kind = r.u8()?;
                    let n = r.vlq()? as usize;
                    let b = r.take(n)?;
                    match kind {
                        TEXT | LYRIC => t.texts.push((tick, kind, decode(b))),
                        3 if t.name.is_empty() => t.name = decode(b).trim().to_string(),
                        0x51 if n == 3 => tempi.push((tick, u32::from_be_bytes([0, b[0], b[1], b[2]]))),
                        0x2F => break,
                        _ => {}
                    }
                    continue;
                }
                0xF0 | 0xF7 => {
                    let n = r.vlq()? as usize;
                    r.take(n)?;
                    continue;
                }
                _ => {}
            }
            if c & 0x80 != 0 {
                status = c;
                c = r.u8()?;
            } else if status == 0 {
                return Err(format!("raita {}: tapahtuma ilman tilatavua", k + 1));
            }
            let (kind, ch) = (status & 0xF0, status & 0x0F);
            let vel = if matches!(kind, 0xC0 | 0xD0) { 0 } else { r.u8()? & 0x7F };
            if ch == 9 || !matches!(kind, 0x80 | 0x90) {
                continue; // rummut eivät laula
            }
            let key = c & 0x7F;
            if let Some(i) = sounding.iter().position(|(h, n)| *h == ch && n.key == key) {
                let (_, n) = sounding.remove(i);
                if tick > n.on {
                    store(ch, RawNote { off: tick, ..n });
                }
            }
            if kind == 0x90 && vel > 0 {
                sounding.push((ch, RawNote { on: tick, off: tick, key, vel }));
            }
        }
        for (ch, n) in sounding {
            if tick > n.on {
                store(ch, RawNote { off: tick, ..n });
            }
        }
        for p in &mut parts {
            p.notes.sort_by_key(|n| (n.on, n.key));
        }
        self.parts.extend(parts);
        self.tracks.push(t);
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// (tick, tapahtuman tavut) -> MIDI-raita
    fn track(ev: &[(u32, Vec<u8>)]) -> Vec<u8> {
        let mut b = Vec::new();
        let mut last = 0;
        for (t, e) in ev {
            let d = t - last;
            last = *t;
            if d >= 128 {
                b.extend([(d >> 7) as u8 | 0x80, d as u8 & 0x7F]);
            } else {
                b.push(d as u8);
            }
            b.extend(e);
        }
        b.extend([0, 0xFF, 0x2F, 0]);
        let mut out = b"MTrk".to_vec();
        out.extend((b.len() as u32).to_be_bytes());
        out.extend(b);
        out
    }

    fn file(tracks: &[Vec<u8>]) -> Vec<u8> {
        let mut out = b"MThd\0\0\0\x06\0\x01".to_vec();
        out.extend((tracks.len() as u16).to_be_bytes());
        out.extend(480u16.to_be_bytes());
        out.extend(tracks.concat());
        out
    }

    fn meta(kind: u8, s: &[u8]) -> Vec<u8> {
        let mut v = vec![0xFF, kind, s.len() as u8];
        v.extend(s);
        v
    }

    /// Neljäsosat 480 tickin välein; `None` = nuotti ilman tavua.
    fn melody(kind: u8, syl: &[Option<&str>]) -> Vec<(u32, Vec<u8>)> {
        let mut ev = Vec::new();
        for (i, s) in syl.iter().enumerate() {
            let t = i as u32 * 480;
            if i > 0 {
                ev.push((t, vec![0x80, 59 + i as u8, 0]));
            }
            if let Some(s) = s {
                ev.push((t, meta(kind, s.as_bytes())));
            }
            ev.push((t, vec![0x90, 60 + i as u8, 96]));
        }
        ev.push((syl.len() as u32 * 480, vec![0x80, 59 + syl.len() as u8, 0]));
        ev
    }

    fn texts(m: &MidiSong) -> Vec<&str> {
        m.singers[0].notes.iter().map(|n| n.text.as_str()).collect()
    }

    fn sung(kind: u8, syl: &[Option<&str>]) -> Vec<String> {
        let m = MidiSong::parse(&file(&[track(&melody(kind, syl))])).unwrap();
        texts(&m).iter().map(|s| s.to_string()).collect()
    }

    #[test]
    fn word_boundaries_from_hyphens_and_spaces() {
        let want = [" di", "es", " i", "re"];
        assert_eq!(sung(5, &[Some("Di-"), Some("es"), Some("i-"), Some("re,")]), want);
        assert_eq!(sung(5, &[Some("di"), Some("es "), Some("i"), Some("re")]), want);
        assert_eq!(sung(5, &[Some(" di"), Some("es"), Some(" i"), Some("re")]), want);
        assert_eq!(sung(5, &[Some("tuu"), Some("laa")]), [" tuu", " laa"]);
    }

    #[test]
    fn melisma_holds_vowel_and_moves_coda_last() {
        assert_eq!(sung(5, &[Some("kaks"), None, None, Some("yö")]), [" ka", "a", "aks", " yö"]);
        assert_eq!(sung(5, &[Some(" ko"), Some("t"), Some(" on")]), [" ko", "ot", " on"]);
    }

    #[test]
    fn karaoke_words_find_their_melody() {
        // säestys ensin, melodia vasta kolmantena; sanat Latin-1:nä omalla raidallaan
        let words = track(&[(0, meta(1, b"@TLaulu")), (0, meta(1, b"\\Y\xf6")), (480, meta(1, b" on")), (960, meta(1, b"/pit")), (1440, meta(1, b"k\xe4"))]);
        let bass = track(&[(0, vec![0x91, 36, 90]), (1900, vec![0x81, 36, 0])]);
        let m = MidiSong::parse(&file(&[words, bass, track(&melody(0x7F, &[None; 4]))])).unwrap();
        assert_eq!(texts(&m), [" yö", " on", " pit", "kä"]);
        assert_eq!(m.singers[0].notes[3].pitch, 63.0);
        assert_eq!((m.singers[0].track, m.singers[0].channel), (2, 0));
        assert!(m.warnings.is_empty(), "{:?}", m.warnings);
    }

    #[test]
    fn tempo_changes_and_settings() {
        let mut ev = vec![(0, meta(1, b"kuiskaaja: voice=luuranko formant=1.3 gain=-2 detune=7 delay=11"))];
        ev.extend(melody(5, &[Some("tu"), Some("tu"), Some("tu")]));
        let tempo = track(&[(0, vec![0xFF, 0x51, 3, 0x0F, 0x42, 0x40]), (480, vec![0xFF, 0x51, 3, 0x07, 0xA1, 0x20])]); // 1 s, sitten 0,5 s
        let m = MidiSong::parse(&file(&[tempo, track(&ev)])).unwrap();
        let s = &m.singers[0];
        let at: Vec<f32> = s.notes.iter().map(|n| n.start).collect();
        assert_eq!(at, [0.0, 1.0, 1.5]);
        assert_eq!((s.voice.unwrap().name, s.formant, s.gain_db, s.detune_cents, s.delay_ms), ("luuranko", 1.3, -2.0, 7.0, 11.0));
        let bad = track(&[(0, meta(1, b"kuiskaaja: voice=kissa")), (0, meta(5, b"tu")), (0, vec![0x90, 60, 90]), (99, vec![0x80, 60, 0])]);
        assert!(MidiSong::parse(&file(&[bad])).unwrap_err().contains("kissa"));
    }

    #[test]
    fn a_choir_is_evened_unless_told_not_to() {
        let voice = |set: &[u8]| {
            let mut ev = vec![(0, meta(1, set))];
            ev.extend(melody(5, &[Some("tu"), Some("tu")]));
            track(&ev)
        };
        let even = |f: &[Vec<u8>]| -> Vec<bool> { MidiSong::parse(&file(f)).unwrap().singers.iter().map(|s| s.even).collect() };
        let (plain, off, on) = (voice(b"kuiskaaja: pan=-0.5 tension=0.3"), voice(b"kuiskaaja: even=0"), voice(b"kuiskaaja: tasaa=1"));
        assert_eq!(even(&[plain.clone()]), [false]);
        assert_eq!(even(&[on]), [true]);
        assert_eq!(even(&[plain.clone(), off]), [true, false]);
        let s = &MidiSong::parse(&file(&[plain])).unwrap().singers[0];
        assert_eq!((s.pan, s.tension), (-0.5, 0.3));
    }

    #[test]
    fn chord_sings_top_note() {
        let ev = [(0, meta(5, b"aa")), (0, vec![0x90, 60, 90]), (0, vec![67, 90]), (480, vec![60, 0]), (480, vec![67, 0])];
        let m = MidiSong::parse(&file(&[track(&ev)])).unwrap();
        assert_eq!(m.singers[0].notes.len(), 1);
        assert_eq!(m.singers[0].notes[0].pitch, 67.0);
        assert_eq!(m.warnings.len(), 1);
    }

    #[test]
    fn renders_every_note_on_time() {
        let m = MidiSong::parse(&file(&[track(&melody(5, &[Some("tuu"), None, None, Some("laa")]))])).unwrap();
        let x = m.render(&[Voice::default()], Prosody::NEUTRAL, 16000);
        for k in 0..4 {
            let a = (k as f32 * 0.5 + 0.1) as f64 * 16000.0;
            let s = &x[a as usize..a as usize + 4000];
            let rms = (s.iter().map(|y| y * y).sum::<f32>() / 4000.0).sqrt();
            assert!(rms > 0.02, "nuotti {k}: {rms}");
        }
        assert!(x.len() < 16000 * 5 / 2, "häntä liian pitkä: {}", x.len());
    }

    #[test]
    fn broken_files_are_errors_not_panics() {
        assert!(MidiSong::parse(b"").is_err());
        assert!(MidiSong::parse(b"RIFFxxxxxxxxxxxxxxx").is_err());
        assert!(MidiSong::parse(&file(&[track(&melody(5, &[None, None]))])).is_err());
        let good = file(&[track(&melody(5, &[Some("tu"), Some("laa"), None]))]);
        for n in 0..good.len() {
            let _ = MidiSong::parse(&good[..n]);
            for x in [0x00, 0x7F, 0x80, 0xFF] {
                let mut b = good.clone();
                b[n] = x;
                let _ = MidiSong::parse(&b);
            }
        }
    }
}
