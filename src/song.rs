//! Laulu: tavut nuotteina. Tavut kulkevat puheen putken läpi (äänteet, koartikulaatio,
//! painotus), minkä jälkeen vokaalit venytetään nuotin mittaisiksi ja konsonantit
//! sijoitetaan juuri ennen iskua. Sävel tulee nuotista ja liukuu nuotista toiseen vokaalin
//! alussa; synteesi lisää vibraton ja laulajan formantin.

use crate::phonemes::{is_pause, SP};
use crate::segs::{self, Release, Seg};
use crate::{check_rate, expand_numbers, loudness, synth, text, Prosody, Voice, TARGET_LUFS};

/// Laulettava tavu tai tauko.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Note<'a> {
    /// Tavun teksti. Välilyönti alussa aloittaa uuden sanan (sanan ensitavu painottuu).
    /// Peräkkäiset tavut ilman välilyöntiä ovat samaa sanaa: `"tu"`, `"pak"`.
    pub text: &'a str,
    /// Sävel MIDI-numerona (60 = C4, 69 = A4 = 440 Hz), murto-osat sallittuja; `None` = tauko.
    pub pitch: Option<f32>,
    /// Kesto iskuina.
    pub beats: f32,
    /// Prosodia (esim. huuto): voimakkuus, jännittyneisyys, hengittävyys, vapina ja painot
    /// vaikuttavat; sävelkorkeus ja tempo tulevat nuoteista.
    pub prosody: Prosody,
}

impl<'a> Note<'a> {
    pub fn new(text: &'a str, pitch: f32, beats: f32) -> Self {
        Note { text, pitch: Some(pitch), beats, prosody: Prosody::NEUTRAL }
    }

    pub fn rest(beats: f32) -> Self {
        Note { text: "", pitch: None, beats, prosody: Prosody::NEUTRAL }
    }
}

/// MIDI-nuotin taajuus (Hz).
pub fn midi_hz(midi: f32) -> f32 {
    440.0 * ((midi - 69.0) / 12.0).exp2()
}

/// Ensimmäinen isku osuu aina tähän kohtaan (s), jotta eri äänten ja stemmojen laulut
/// pysyvät tahdissa, vaikka ensimmäisen tavun alkukonsonantit olisivat eripituisia.
pub const SONG_LEAD_IN_S: f32 = 0.25;

/// Lyhin vokaali (s), vaikka nuotti olisi konsonanteille liian lyhyt.
const MIN_VOWEL_S: f32 = 0.04;

/// Renderöi laulun liukulukunäytteiksi; `tempo_bpm` on iskua minuutissa (20..400).
/// Taso normalisoidaan kuten puheessa ([`TARGET_LUFS`]). Kuiskaavat äänet kuiskaavat
/// laulun: rytmi säilyy ja sävel kuuluu vain pienenä formanttisiirtona.
///
/// # Panics
/// Jos `sample_rate` ei ole tuetulla välillä.
pub fn render_song(notes: &[Note<'_>], tempo_bpm: f32, voice: &Voice, sample_rate: u32) -> Vec<f32> {
    check_rate(sample_rate);
    let fs = sample_rate as f32;
    let tempo = if tempo_bpm.is_finite() { tempo_bpm.clamp(20.0, 400.0) } else { 100.0 };
    let beat = 60.0 / tempo * fs;

    let mut raw = text::Raw::default();
    for (k, n) in notes.iter().enumerate() {
        if n.pitch.is_some() {
            raw.append(&expand_numbers(n.text), k);
        }
    }
    let toks = text::to_toks(&raw);
    let mut prosody: Vec<Prosody> = notes.iter().map(|n| n.prosody.clamped()).collect();
    if prosody.is_empty() {
        prosody.push(Prosody::NEUTRAL);
    }
    // legato: sanavälit pois, rytmin hoitavat nuotit
    let built: Vec<Seg> = segs::build(&toks, &prosody, voice, fs, Release::Soft).into_iter().filter(|s| !is_pause(s.code)).collect();
    let seg = arrange(&built, notes, beat, fs);
    let mut out = synth::synthesize(&seg, voice, fs);
    loudness::normalize_with_gain(&mut out.samples, &out.gain, sample_rate, TARGET_LUFS);
    out.samples
}

/// Nuotin osat: alkukonsonantit (ennen iskua), vokaalit (venyvät) ja muut (kiinteät).
#[derive(Default, Clone)]
struct Parts {
    segs: Vec<Seg>,
    onset: usize,
    fixed: usize,
    vowels: usize,
}

fn arrange(built: &[Seg], notes: &[Note<'_>], beat: f32, fs: f32) -> Vec<Seg> {
    let mut parts = vec![Parts::default(); notes.len()];
    for s in built {
        if let Some(p) = parts.get_mut(s.span) {
            p.segs.push(*s);
        }
    }
    // melisma: kun sama vokaali jatkuu nuotilta toiselle ("i", "i"), tekstin käsittely yhdistää parin
    // yhdeksi pitkäksi vokaaliksi ja jälkimmäinen nuotti jäisi ilman vokaalia eli äänettömäksi
    for k in 1..parts.len() {
        let same = |a: &str, b: &str| {
            let (x, y) = (a.chars().last(), b.chars().next());
            x.is_some() && x.map(|c| c.to_lowercase().to_string()) == y.map(|c| c.to_lowercase().to_string())
        };
        if notes[k].pitch.is_none() || notes[k - 1].pitch.is_none() || !same(notes[k - 1].text, notes[k].text) {
            continue;
        }
        if parts[k].segs.iter().any(|s| s.vowel) {
            continue;
        }
        if let Some(v) = parts[k - 1].segs.last().filter(|s| s.vowel).copied() {
            parts[k].segs.insert(0, Seg { span: k, ..v });
        }
    }
    // legato: alkukonsonantit pysyvät edellisen nuotin sävelessä ja sävel liukuu uuteen
    // vokaalin alussa (tauon jälkeen nuotti alkaa suoraan omasta sävelestään)
    let mut prev_hz = 0.0;
    for (p, n) in parts.iter_mut().zip(notes) {
        let hz = n.pitch.map_or(0.0, midi_hz);
        let first_vowel = p.segs.iter().position(|s| s.vowel).unwrap_or(p.segs.len());
        for (i, s) in p.segs.iter_mut().enumerate() {
            s.note_hz = if i < first_vowel && prev_hz > 0.0 { prev_hz } else { hz };
            if i < first_vowel {
                p.onset += s.len;
            } else if s.vowel {
                p.vowels += s.len;
            } else {
                p.fixed += s.len;
            }
        }
        prev_hz = hz;
    }

    let min_vowel = (MIN_VOWEL_S * fs) as usize;
    let mut out: Vec<Seg> = Vec::with_capacity(built.len() + notes.len() + 1);
    // esiväli: ensimmäinen isku kohtaan SONG_LEAD_IN_S
    let onset0 = parts.first().map_or(0, |p| p.onset);
    let first_hz = notes.iter().find_map(|n| n.pitch).map_or(0.0, midi_hz);
    out.push(Seg {
        code: SP,
        len: ((SONG_LEAD_IN_S * fs) as usize).saturating_sub(onset0),
        note_hz: first_hz,
        span: usize::MAX,
        f1: 500.0,
        f2: 1500.0,
        f3: 2500.0,
        tau: 0.02,
        ..Default::default()
    });
    for k in 0..notes.len() {
        let dur = (notes[k].beats.max(0.0) * beat) as usize;
        // seuraavan nuotin alkukonsonantit soivat ennen sen iskua, siis tämän nuotin ajalla
        let next_onset = parts.get(k + 1).map_or(0, |p| p.onset);
        let next_hz = notes[k + 1..].iter().find_map(|n| n.pitch).map_or(0.0, midi_hz);
        if notes[k].pitch.is_none() || parts[k].segs.is_empty() {
            let mut rest = Seg { code: SP, len: dur.saturating_sub(next_onset), note_hz: next_hz, span: k, ..Default::default() };
            if let Some(l) = out.last() {
                (rest.f1, rest.f2, rest.f3, rest.sentence) = (l.f1, l.f2, l.f3, l.sentence);
            } else {
                (rest.f1, rest.f2, rest.f3) = (500.0, 1500.0, 2500.0);
            }
            rest.tau = 0.02;
            out.push(rest);
            continue;
        }
        let p = &parts[k];
        let target = dur.saturating_sub(p.fixed + next_onset).max(min_vowel * p.segs.iter().filter(|s| s.vowel).count());
        let scale = if p.vowels > 0 { target as f32 / p.vowels as f32 } else { 1.0 };
        for s in &p.segs {
            let mut s = *s;
            if s.vowel {
                s.len = (s.len as f32 * scale) as usize;
            }
            out.push(s);
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn midi() {
        assert_eq!(midi_hz(69.0), 440.0);
        assert!((midi_hz(60.0) - 261.63).abs() < 0.01);
    }

    fn notes() -> Vec<Note<'static>> {
        vec![Note::new("Tuu", 60.0, 1.0), Note::new(" tuu", 62.0, 1.0), Note::rest(1.0), Note::new(" laa", 64.0, 2.0)]
    }

    #[test]
    fn repeated_vowel_keeps_sounding() {
        let v = Voice::by_name("mies").unwrap();
        let fs = 16000;
        let n = [Note::new(" ki", 60.0, 1.0), Note::new("i", 62.0, 1.0), Note::new("i", 64.0, 1.0), Note::new("il", 65.0, 1.0), Note::new("la", 60.0, 1.0)];
        let x = render_song(&n, 120.0, &v, fs);
        let rms = |a: f32, b: f32| {
            let s = &x[(a * fs as f32) as usize..(b * fs as f32) as usize];
            (s.iter().map(|y| y * y).sum::<f32>() / s.len() as f32).sqrt()
        };
        let first = rms(0.35, 0.65);
        for k in 1..4 {
            let t = SONG_LEAD_IN_S + 0.5 * k as f32;
            assert!(rms(t + 0.1, t + 0.35) > 0.3 * first, "nuotti {k} jäi hiljaiseksi");
        }
    }

    #[test]
    fn timing_follows_beats() {
        let v = Voice::by_name("mies").unwrap();
        let fs = 16000;
        let parts = {
            let mut raw = text::Raw::default();
            for (k, n) in notes().iter().enumerate() {
                if n.pitch.is_some() {
                    raw.append(n.text, k);
                }
            }
            let t = text::to_toks(&raw);
            let built: Vec<Seg> = segs::build(&t, &[Prosody::NEUTRAL; 4], &v, fs as f32, Release::Soft)
                .into_iter()
                .filter(|s| !is_pause(s.code))
                .collect();
            arrange(&built, &notes(), 0.5 * fs as f32, fs as f32)
        };
        // esiväli + 5 iskua à 0,5 s; ensimmäinen vokaali alkaa täsmälleen esivälin kohdalla
        let total: usize = parts.iter().map(|s| s.len).sum();
        let first_vowel: usize = parts.iter().take_while(|s| !s.vowel).map(|s| s.len).sum();
        let lead = (SONG_LEAD_IN_S * fs as f32) as usize;
        assert_eq!(first_vowel, lead);
        let expect = lead + (5.0 * 0.5 * fs as f32) as usize;
        assert!(total.abs_diff(expect) < fs as usize / 100, "{total} vs {expect}");
        assert!(parts.iter().any(|s| s.code == SP && s.len > fs as usize / 4), "tauko puuttuu");
    }
}
