//! Tokenit -> segmentit: kestot, painotus, klusiilien sulkeuma + purkaus, koartikulaatio.

use crate::phonemes::{self as ph, is_event, is_front, is_pause, is_vowel, Phoneme, LAUGH, NG, SIGH, SP};
use crate::prosody::Prosody;
use crate::text::{analyse, Tok};
use crate::voice::Voice;

/// Huutomerkkiin päättyvän lauseen painotavujen lisäkorostus.
const EXCL_ACCENT: f32 = 0.5;
/// Staccaton sanaväliin lisäämä tauko (ms) täydellä voimakkuudella.
const STACCATO_GAP_MS: f32 = 220.0;
/// Staccaton sanan loppuvokaalin pidennys ja sävelen lasku (puolisäveliä) täydellä
/// voimakkuudella: monitavuisen sanan alku on korkealla, loppu matalalla ("Ä-lä").
const STACCATO_FINAL_LEN: f32 = 0.25;
const STACCATO_FINAL_FALL_ST: f32 = 4.0;

/// Hätäisyys: sanakohtaisen tempon vaihtelu (±); sanavälit kutistuvat, sanat juoksevat yhteen.
const HESITATE_TEMPO: f32 = 0.25;
/// Venytys: sanan ja fraasin loppuvokaalin pidennys, sävelen lasku ja sanavälin lisätauko (ms).
const DRAG_FINAL_LEN: f32 = 0.45;
const DRAG_PHRASE_LEN: f32 = 0.50;
const DRAG_FINAL_FALL: f32 = 0.06;
const DRAG_GAP_MS: f32 = 60.0;
/// Venytys: sävel laskee portaittain joka sanalla (puolisäveliä sanaa kohden, enintään).
const DRAG_STEP_ST: f32 = 1.0;
const DRAG_STEP_MAX_ST: f32 = 4.0;
/// Hyppivä rytmi: painotavun sävelnousu ja kestomuutos.
const BOUNCE_F0: f32 = 0.14;
const BOUNCE_LEN: f32 = 0.15;

/// Klusiilien k, p ja t laukeaminen.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Release {
    /// Puhe: terävä isku, k:n sointi seuraavan vokaalin mukaan ja henkäys ennen vokaalia.
    Sharp,
    /// Laulu: lyhyt pehmeä purkaus.
    Soft,
}

/// k:n, p:n ja t:n terävä laukeaminen puheessa. Arvot on valittu kuuntelemalla. Kestot (ms) eivät
/// nopeudu puhenopeuden mukana, koska isku ei nopeassakaan puheessa juuri lyhene.
struct Sharp {
    /// purkauksen voima foneemitaulukon arvoon nähden, vaimeneminen (s) ja kesto
    amp: f32,
    tau: f32,
    burst_ms: f32,
    /// laukeamishetken isku formantteihin
    click: f32,
    /// henkäys ennen vokaalia
    vot_ms: f32,
}
const SHARP_K: Sharp = Sharp { amp: 2.8, tau: 0.007, burst_ms: 16.0, click: 0.6, vot_ms: 18.0 };
/// p on huuliäänne: matala isku, jonka huulten avautuminen pehmentää.
const SHARP_P: Sharp = Sharp { amp: 3.5, tau: 0.005, burst_ms: 11.0, click: 1.3, vot_ms: 13.0 };
/// t on lyhyt: pitkä kohina kuulostaisi "ts":ltä.
const SHARP_T: Sharp = Sharp { amp: 5.0, tau: 0.0025, burst_ms: 7.0, click: 0.7, vot_ms: 11.0 };
/// Sulkeuman pidennys, henkäyksen voima sekä sanan lopun pidempi ja heikompi henkäys.
const SHARP_CLOSURE: f32 = 1.25;
const SHARP_ASP: f32 = 0.3;
const SHARP_FINAL_LEN: f32 = 2.2;
const SHARP_FINAL_AMP: f32 = 0.6;
/// Kuiskatun sanan lopun t. Vokaalitkin ovat kuiskatessa kohinaa, joten tavallinen isku hukkuu.
/// Vokaali kääntyy kohti t:tä (kesto ms, voima), kieli sulkee (kesto ms, vuoto), ja purkaus nousee
/// pehmeästi ja sulaa edeltävän vokaalin väriseen, vaimenevaan henkäykseen. Arvot on valittu korvalla:
/// terävä alku napsahtaa, pitkä s-mäinen kohina kuulostaa "tsup":lta ja yli 100 ms:n sulkeuma irrottaa t:n sanasta.
/// Kuiskattu t ja p muualla kuin t sanan lopussa: ei iskua formantteihin, purkaus nousee pehmeästi ja
/// henkäys alkaa jo sen aikana. Hyppy hiljaisuudesta kuuluu napsahduksena.
struct SoftStop {
    amp: f32,
    tau: f32,
    /// nousuaika (s)
    attack: f32,
    breath: f32,
}
const WHISPER_T: SoftStop = SoftStop { amp: 2.4, tau: 0.007, attack: 0.014, breath: 0.58 };
const WHISPER_P: SoftStop = SoftStop { amp: 2.2, tau: 0.007, attack: 0.012, breath: 0.45 };
const WHISPER_SOFT_MS: f32 = 14.0;
/// Ilma vuotaa vähän sulkeuman läpi, joten purkaus ei ala täydestä hiljaisuudesta.
const WHISPER_LEAK: f32 = 0.02;
const WHISPER_T_FINAL_ATTACK: f32 = 0.026;
const WHISPER_T_GLIDE: (f32, f32) = (28.0, 0.4);
const WHISPER_T_CLOSURE: (f32, f32) = (38.0, 0.03);
const WHISPER_T_BURST: (f32, f32) = (2.2, 0.009); // voima, aikavakio (s)
const WHISPER_T_BREATH: (f32, f32) = (0.88, 0.022); // voima, aikavakio (s)

/// Kuiskattu l: formantit, voimakkuus vokaaliin nähden, sivuaukon sointi (ks. `Seg::lateral`) ja siirtymän
/// aikavakio vokaalista (s). Tasainen kohina ja hidas liuku kuulostivat lespaukselta (th). Valittu korvalla.
const WHISPER_L_F: (f32, f32, f32) = (380.0, 1350.0, 2800.0);
const WHISPER_L_AMP: f32 = 0.74;
const WHISPER_L_LATERAL: f32 = 0.6;
const WHISPER_L_TAU: f32 = 0.011;

/// Toistettava näennäissatunnaisluku 0..1 (sama teksti kuulostaa joka kerta samalta).
fn hash01(x: u32) -> f32 {
    let mut h = x.wrapping_mul(0x9E37_79B1) ^ 0x85EB_CA6B;
    h ^= h >> 15;
    h = h.wrapping_mul(0x2C1B_3C6D);
    h ^= h >> 12;
    (h >> 8) as f32 / (1u32 << 24) as f32
}

/// Nauru: henkäys + lyhyt vokaali muutaman kerran (~5 Hz), sävel ja voimakkuus laskevat.
fn push_laugh(seg: &mut Vec<Seg>, base: Seg, ms: f32) {
    const PULSES: usize = 5;
    // kevyt, korkea ja kirkas nauru ("helinä"): e-vokaali, korkea alku
    let a = ph::find(b'a').expect("a");
    let e = ph::find(b'e').expect("e");
    let h = ph::find(b'h').expect("h");
    for k in 0..PULSES {
        let amp = 1.0 - 0.12 * k as f32;
        // a:n ja e:n välimaasto: avoin mutta kirkas
        let fm = (0.5 * (a.f1 + e.f1), 0.5 * (a.f2 + e.f2), 0.5 * (a.f3 + e.f3));
        let mut hs = Seg { code: b'h', asp: h.asp * 1.4 * amp, len: samples(65.0, ms), ..base };
        (hs.f1, hs.f2, hs.f3) = fm;
        seg.push(hs);
        let last = k + 1 == PULSES;
        let mut vs = Seg {
            code: b'a',
            vowel: true,
            stressed: true,
            av: a.av * 0.85 * amp,
            asp: 0.18 * amp, // henkäisevä
            f0mul: 0.80 - 0.07 * k as f32,
            len: samples(if last { 140.0 } else { 95.0 }, ms),
            ..base
        };
        (vs.f1, vs.f2, vs.f3) = fm;
        seg.push(vs);
    }
    let mut tail = Seg { code: b'h', asp: h.asp * 0.6, len: samples(90.0, ms), ..base };
    (tail.f1, tail.f2, tail.f3) = (a.f1, a.f2, a.f3);
    seg.push(tail);
}

/// Huokaus: kuuluva sisäänhengitys, tauko ja henkäisevä uloshengitys laskevalla sävelellä,
/// perään tauko, jotta seuraava sana alkaa puhtaasti.
fn push_sigh(seg: &mut Vec<Seg>, base: Seg, ms: f32) {
    let h = ph::find(b'h').expect("h");
    let mut inhale = Seg { code: b'h', asp: h.asp * 0.55, len: samples(240.0, ms), ..base };
    (inhale.f1, inhale.f2, inhale.f3) = (500.0, 1700.0, 2700.0);
    seg.push(inhale);
    seg.push(Seg { code: SP, len: samples(70.0, ms), ..inhale });
    let mut ex = Seg { code: b'h', asp: h.asp * 1.6, len: samples(90.0, ms), ..base };
    (ex.f1, ex.f2, ex.f3) = (650.0, 1200.0, 2500.0);
    seg.push(ex);
    seg.push(Seg {
        vowel: true,
        stressed: true,
        code: b'a',
        av: 0.35,
        asp: h.asp * 1.2,
        f0mul: -0.12,
        len: samples(230.0, ms),
        ..ex
    });
    seg.push(Seg { asp: h.asp * 0.7, len: samples(120.0, ms), ..ex });
    seg.push(Seg { code: SP, vowel: false, av: 0.0, asp: 0.0, len: samples(180.0, ms), ..ex });
}

/// k:n, p:n tai t:n purkaus ja sitä seuraava henkäys. `b` on purkaus foneemitaulukon arvoilla.
fn push_sharp_release(seg: &mut Vec<Seg>, mut b: Seg, next: Option<&Tok>, whisper: bool, fs: f32) {
    let r = match b.code {
        b'k' => SHARP_K,
        b'p' => SHARP_P,
        _ => SHARP_T,
    };
    let vowel = next.and_then(|x| ph::find(x.code)).filter(|x| x.has(ph::VOWEL));
    let last = next.is_none_or(|x| is_pause(x.code));
    if whisper && last && b.code == b't' {
        // purkaus ja henkäys ovat yksi ele: lyhyt kohina hammasvallista sulaa henkäykseen, joka soi
        // edeltävän vokaalin värisenä ja vaimenee tasaisesti (ei koputusta, ei s:ää, ei katkeavaa loppua)
        let pv = seg.iter().rev().find(|s| s.vowel).map_or((500.0, 1500.0, 2500.0), |v| (v.f1, v.f2, v.f3));
        (b.burst, b.burst_tau, b.ffc, b.fbw) = (true, WHISPER_T_BURST.1, 3900.0, 3600.0);
        b.click = 0.0;
        b.af *= WHISPER_T_BURST.0;
        b.asp = WHISPER_T_BREATH.0;
        b.attack = WHISPER_T_FINAL_ATTACK;
        b.asp_tau = WHISPER_T_BREATH.1;
        (b.f1, b.f2, b.f3) = (0.35 * 300.0 + 0.65 * pv.0, 0.5 * (1750.0 + pv.1), 0.5 * (2650.0 + pv.2));
        b.len = samples(WHISPER_T_BREATH.1 * 5000.0, fs / 1000.0);
        seg.push(b);
        return;
    }
    (b.ffc, b.fbw) = match b.code {
        // k:n tunnistaa siitä, että purkaus soi seuraavan vokaalin F2:n lähellä
        b'k' => ((1.12 * vowel.map_or(1700.0, |x| x.f2) + 300.0).clamp(1050.0, 3000.0), 900.0),
        b'p' => (900.0, 1600.0),
        _ => (4300.0, 4000.0),
    };
    b.af *= r.amp;
    b.burst_tau = r.tau;
    b.click = r.click;
    b.len = samples(r.burst_ms, fs / 1000.0);
    let soft = match b.code {
        b't' if whisper => Some(WHISPER_T),
        b'p' if whisper => Some(WHISPER_P),
        _ => None,
    };
    if let Some(q) = &soft {
        b.click = 0.0;
        b.af = b.af / r.amp * q.amp;
        (b.burst_tau, b.attack, b.asp) = (q.tau, q.attack, q.breath);
        b.len = samples(WHISPER_SOFT_MS, fs / 1000.0);
    }
    seg.push(b);
    if vowel.is_none() && !last {
        return; // konsonantin edellä ei henkäystä
    }
    let mut h = Seg { burst: false, burst_tau: 0.0, attack: 0.0, click: 0.0, af: 0.0, ..b };
    let (amp, len) = if last { (SHARP_FINAL_AMP, SHARP_FINAL_LEN) } else { (1.0, 1.0) };
    h.asp = soft.as_ref().map_or(SHARP_ASP, |q| q.breath) * amp;
    h.len = samples(r.vot_ms * len, fs / 1000.0);
    match vowel {
        Some(x) => (h.f1, h.f2, h.f3) = (0.5 * (h.f1 + x.f1), 0.5 * (h.f2 + x.f2), 0.5 * (h.f3 + x.f3)),
        None => h.f1 = 400.0,
    }
    seg.push(h);
}

/// Onko token `i` sanansa viimeinen vokaali (seuraava vokaali tulee vasta tauon jälkeen).
fn word_final_vowel(t: &[Tok], i: usize) -> bool {
    is_vowel(t[i].code)
        && t[i + 1..]
            .iter()
            .take_while(|x| !is_pause(x.code))
            .all(|x| !is_vowel(x.code))
        && t[i + 1..].iter().any(|x| is_pause(x.code))
}

#[derive(Debug, Clone, Copy, Default)]
pub struct Seg {
    pub f1: f32,
    pub f2: f32,
    pub f3: f32,
    pub av: f32,
    pub asp: f32,
    pub af: f32,
    pub ffc: f32,
    pub fbw: f32,
    /// painotus (F0-kerroin)
    pub f0mul: f32,
    /// näytteinä
    pub len: usize,
    pub trill: bool,
    pub nasal: bool,
    pub vowel: bool,
    /// foneemikoodi
    pub code: u8,
    pub long: bool,
    /// sanan ensimmäinen tavu
    pub stressed: bool,
    /// siirtymän aikavakio tähän segmenttiin, s
    pub tau: f32,
    /// lauseen numero
    pub sentence: usize,
    /// spanin prosodia (huutomerkin korostus mukaan lukien)
    pub pro: Prosody,
    /// terävän purkauksen vaimeneminen (s), 0 = pehmeä purkaus
    pub burst_tau: f32,
    /// purkauksen henkäyksen vaimeneminen (s), 0 = tasainen
    pub asp_tau: f32,
    /// purkauksen nousuaika (s), 0 = heti
    pub attack: f32,
    /// kuiskatun l:n sivuaukon sointi 0..1: kapeat formantit, vaimentuma 2 kHz:n seudulla, tumma
    pub lateral: f32,
    /// laukeamishetken isku formantteihin
    pub click: f32,
    /// klusiilin purkaus (vaimenee nopeasti, ks. synth)
    pub burst: bool,
    /// sävelsiirto puolisävelinä (venytyksen sanoittainen lasku), tasoitetaan synteesissä
    pub st_off: f32,
    /// minkä spanin (laulussa nuotin) tokenista segmentti tuli
    pub span: usize,
    /// laulun sävel (Hz); 0 = puhetta, intonaatio lasketaan synteesissä
    pub note_hz: f32,
}

/// Äänneluokan siirtymäaika (s): kuinka nopeasti formantit liikkuvat.
fn class_tau(code: u8) -> f32 {
    match code {
        b'p' | b't' | b'k' | b'b' | b'd' | b'g' => 0.010,
        b'm' | b'n' | NG => 0.014,
        b's' | b'f' => 0.012,
        b'r' => 0.018,
        b'l' | b'v' => 0.020,
        b'j' => 0.030,
        b'h' => 0.022,
        c if is_vowel(c) => 0.022,
        _ => 0.014,
    }
}

/// Locus-yhtälön kulmakerroin: kuinka paljon konsonantin F2 mukautuu seuraavaan vokaaliin.
fn class_coart(code: u8) -> f32 {
    match code {
        b'p' | b'b' | b'm' => 0.45,
        b't' | b'd' | b'n' => 0.30,
        b'k' | b'g' | NG => 0.55,
        b'l' => 0.45,
        b'r' => 0.40,
        b'v' => 0.35,
        b's' | b'f' => 0.30,
        b'j' => 0.15,
        _ => 0.0,
    }
}

fn samples(ms: f32, sr_ms: f32) -> usize {
    (ms * sr_ms).max(0.0) as usize
}

/// h: lainaa seuraavan (saman fraasin) tai edellisen vokaalin formantit, muuten a:n.
fn h_vowel(t: &[Tok], i: usize) -> &'static Phoneme {
    let next = t[i + 1..]
        .iter()
        .take_while(|x| !is_pause(x.code))
        .find(|x| is_vowel(x.code));
    let prev = || t[..i].iter().rev().find(|x| is_vowel(x.code));
    next.or_else(prev)
        .and_then(|x| ph::find(x.code))
        .or_else(|| ph::find(b'a'))
        .expect("a on taulukossa")
}

/// `prosody[k]` on spanin `k` prosodia (tokenin `span`-kenttä viittaa siihen).
pub fn build(t: &[Tok], prosody: &[Prosody], v: &Voice, fs: f32, release: Release) -> Vec<Seg> {
    let nt = t.len();
    let mut seg: Vec<Seg> = Vec::with_capacity(nt * 2);
    let (mut word_start, mut stress_open) = (true, false);
    let nat = v.natural;
    let info = analyse(t);
    // sanakohtainen sävelhuippu madaltuu lauseen edetessä
    let word_frac = |i: usize| {
        let n = info[i].sent_words;
        if n > 1 { info[i].word as f32 / (n - 1) as f32 } else { 0.0 }
    };

    for i in 0..nt {
        let mut pro = prosody[t[i].span];
        if is_event(t[i].code) {
            let ms = fs / 1000.0 / (v.speed * pro.rate);
            let base = Seg { code: SP, sentence: info[i].sentence, pro, span: t[i].span, ..Default::default() };
            if t[i].code == LAUGH {
                push_laugh(&mut seg, base, ms);
            } else if t[i].code == SIGH {
                push_sigh(&mut seg, base, ms);
            }
            (word_start, stress_open) = (true, false);
            continue;
        }
        let Some(p) = ph::find(t[i].code) else { continue };
        if info[i].exclaim {
            pro.accent += EXCL_ACCENT;
        }
        let mut ms = fs / 1000.0 / (v.speed * pro.rate);
        if pro.hesitate > 0.0 {
            // sanakohtainen tempo vaihtelee: osa sanoista kiirehtii, osa takeltelee
            let r = hash01((info[i].sentence as u32) << 12 | info[i].word as u32) * 2.0 - 1.0;
            ms /= 1.0 + HESITATE_TEMPO * pro.hesitate * r;
        }
        let mut s = Seg {
            f1: p.f1,
            f2: p.f2,
            f3: p.f3,
            av: p.av,
            asp: p.asp,
            af: p.af,
            ffc: p.ffc,
            fbw: p.fbw,
            nasal: p.has(ph::NASAL),
            trill: p.has(ph::TRILL),
            vowel: p.has(ph::VOWEL),
            code: t[i].code,
            long: t[i].long,
            sentence: info[i].sentence,
            pro,
            span: t[i].span,
            ..Default::default()
        };
        if v.whisper && s.code == b'l' {
            (s.f1, s.f2, s.f3) = WHISPER_L_F;
            s.av *= WHISPER_L_AMP;
            s.lateral = WHISPER_L_LATERAL;
        }
        if pro.drag > 0.0 {
            // jokainen sana alkaa edellistä matalammalta
            s.st_off = -(DRAG_STEP_ST * pro.drag * info[i].word as f32).min(DRAG_STEP_MAX_ST);
        }

        if p.has(ph::PAUSE) {
            s.len = samples(p.dur * pro.pause_mul, ms);
            if v.whisper && s.code == ph::SP {
                s.len *= 2; // kuiskaus: selvemmät sanarajat
            }
            if s.code == SP {
                s.len += samples(STACCATO_GAP_MS * pro.staccato, ms);
                s.len += samples(DRAG_GAP_MS * pro.drag, ms);
                if pro.hesitate > 0.0 {
                    s.len = (s.len as f32 * (1.0 - pro.hesitate)) as usize;
                }
            }
            // tauon formantit: pidä edellisen arvot, ettei tasoitus hyppää
            (s.f1, s.f2, s.f3) = match seg.last() {
                Some(l) => (l.f1, l.f2, l.f3),
                None => (500.0, 1500.0, 2500.0),
            };
            seg.push(s);
            word_start = true;
            stress_open = false;
            continue;
        }

        // duraatiokerroin luonnollisuudesta
        let mut dm = 1.0f32;

        if p.has(ph::VOWEL) {
            if word_start {
                stress_open = true;
                word_start = false;
            }
            let wf = word_frac(i);
            // korostus: suurempi sävelhuippu, pidempi ja voimakkaampi painotavu
            let acc_f0 = (1.0 + pro.accent).max(0.0);
            if stress_open {
                s.f0mul = ((1.0 - nat) * 0.15 + nat * (0.22 - 0.12 * wf)) * acc_f0;
                s.stressed = true;
                dm *= 1.0 + nat * 0.10;
                dm *= 1.0 + 0.15 * pro.accent;
                s.f0mul += BOUNCE_F0 * pro.bounce;
                dm *= 1.0 + BOUNCE_LEN * pro.bounce;
                let acc_amp = (1.0 + 0.5 * pro.accent).max(0.3);
                s.av *= acc_amp;
                s.asp *= acc_amp;
            } else {
                if info[i].syl == 1 {
                    // huipun jälkeinen lasku jatkuu toiselle tavulle
                    s.f0mul = nat * 0.30 * (0.22 - 0.12 * wf) * acc_f0;
                }
                // painottomat tavut heikkenevät korostettaessa: kontrasti kasvaa
                dm *= 1.0 - BOUNCE_LEN * pro.bounce;
                let unacc_amp = (1.0 - 0.2 * pro.accent).clamp(0.4, 1.3);
                s.av *= unacc_amp;
                s.asp *= unacc_amp;
            }
            if info[i].halflong {
                dm *= 1.0 + nat * 0.40;
            }
            if pro.staccato > 0.0 && word_final_vowel(t, i) {
                // jokainen sana päättyy kuin oma lausahduksensa
                dm *= 1.0 + STACCATO_FINAL_LEN * pro.staccato;
                if info[i].syl > 0 {
                    s.st_off -= STACCATO_FINAL_FALL_ST * pro.staccato;
                }
            }
            if pro.drag > 0.0 && word_final_vowel(t, i) {
                dm *= 1.0 + DRAG_FINAL_LEN * pro.drag;
                s.f0mul -= DRAG_FINAL_FALL * pro.drag;
            }
            if info[i].phrase_final {
                dm *= 1.0 + nat * 0.30;
                dm *= 1.0 + DRAG_PHRASE_LEN * pro.drag;
            }
        } else if !word_start && stress_open {
            stress_open = false; // ensimmäinen tavu päättyi
        }

        if p.has(ph::ASP) {
            let q = h_vowel(t, i);
            (s.f1, s.f2, s.f3) = (q.f1, q.f2, q.f3);
        }

        if p.has(ph::STOP) {
            // sulkeuma: hiljaisuus (tai heikko soinnillisuus) lokusformanteilla
            let mut cl = s;
            cl.af = 0.0;
            cl.asp = 0.0;
            let sharp = release == Release::Sharp && matches!(t[i].code, b'k' | b'p' | b't');
            cl.len = samples(p.dur * if t[i].long { 2.2 } else { 1.0 } * if release == Release::Sharp { SHARP_CLOSURE } else { 1.0 }, ms);
            if sharp && v.whisper && t[i].code == b't' && t.get(i + 1).is_none_or(|x| is_pause(x.code)) {
                // t kuuluu ennen kaikkea vokaalin lopusta: kieli nousee hammasvalliin (F1 laskee, F2 -> t)
                let mut tr = cl;
                tr.asp = WHISPER_T_GLIDE.1;
                tr.len = samples(WHISPER_T_GLIDE.0, fs / 1000.0);
                seg.push(tr);
                cl.asp = WHISPER_T_CLOSURE.1;
                cl.len = samples(WHISPER_T_CLOSURE.0, fs / 1000.0);
            }
            if sharp && v.whisper && matches!(t[i].code, b't' | b'p') && cl.asp == 0.0 {
                cl.asp = WHISPER_LEAK;
            }
            seg.push(cl);
            // purkaus: lyhyt kohinapurske
            let mut b = s;
            b.burst = true;
            if sharp {
                push_sharp_release(&mut seg, b, t.get(i + 1), v.whisper, fs);
                continue;
            }
            if matches!(t[i].code, b'k' | b'g') {
                let nx = t.get(i + 1).map_or(b'a', |x| x.code);
                b.ffc = if is_front(nx) { 3000.0 } else { 1800.0 };
            }
            b.len = samples(p.burst, ms);
            seg.push(b);
            continue;
        }

        let mul = match (t[i].long, p.has(ph::VOWEL)) {
            (false, _) => 1.0,
            (true, true) => ph::LONG_MUL_VOWEL,
            (true, false) => ph::LONG_MUL_CONS,
        };
        s.len = samples(p.dur * mul * dm, ms);
        seg.push(s);
    }

    coarticulate(&mut seg, nat);
    seg
}

/// Siirtymäajat, konsonanttien lokusten mukautuminen ja painottomien vokaalien reduktio.
fn coarticulate(seg: &mut [Seg], nat: f32) {
    let ns = seg.len();
    for i in 0..ns {
        let code = seg[i].code;

        // siirtymän aikavakio: rajan molempien äänteiden keskiarvo
        let mut tb = class_tau(code);
        if i > 0 && !is_pause(seg[i - 1].code) {
            tb = 0.5 * (tb + class_tau(seg[i - 1].code));
            if seg[i].vowel && seg[i - 1].vowel && seg[i - 1].code != code {
                tb = 0.032; // diftongi liukuu
            }
        }
        if seg[i].lateral > 0.0 && i > 0 && seg[i - 1].vowel {
            tb = WHISPER_L_TAU; // vokaali -> l: kieli osuu hammasvalliin nopeasti, pitkä liuku lespaa
        }
        seg[i].tau = (1.0 - nat) * 0.014 + nat * tb;
        if is_pause(code) || nat <= 0.0 {
            continue;
        }

        if !seg[i].vowel && code != b'h' {
            // konsonantin lokus mukautuu seuraavaan (tai edelliseen) vokaaliin
            let next = (i + 1..ns)
                .find(|&j| seg[j].vowel || is_pause(seg[j].code))
                .filter(|&j| seg[j].vowel);
            let target = next.or_else(|| (0..i).rev().find(|&j| seg[j].vowel));
            if let Some(j) = target {
                let (tf2, tf3) = (seg[j].f2, seg[j].f3);
                let k = class_coart(code) * nat;
                let s = &mut seg[i];
                s.f2 += k * (tf2 - s.f2);
                s.f3 += 0.5 * k * (tf3 - s.f3);
            }
        } else if seg[i].vowel && !seg[i].stressed && !seg[i].long {
            // painottoman lyhyen vokaalin reduktio kohti neutraalia
            let k = 0.15 * nat;
            let s = &mut seg[i];
            s.f1 += k * (500.0 - s.f1);
            s.f2 += k * (1500.0 - s.f2);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::text;

    fn build_word(w: &str, release: Release) -> Vec<Seg> {
        let mut raw = text::Raw::default();
        raw.append(w, 0);
        build(&text::to_toks(&raw), &[Prosody::NEUTRAL], &Voice::default(), 16000.0, release)
    }

    fn burst(w: &str, release: Release) -> (Seg, Option<Seg>) {
        let s = build_word(w, release);
        let i = s.iter().position(|s| s.burst).unwrap();
        (s[i], s.get(i + 1).copied())
    }

    #[test]
    fn k_release_follows_the_vowel() {
        let f = |w| burst(w, Release::Sharp).0.ffc;
        assert!(f("ku") < f("ka") && f("ka") < f("ki"), "{} {} {}", f("ku"), f("ka"), f("ki"));
    }

    #[test]
    fn release_is_aspirated_before_vowel_and_at_word_end_only() {
        let asp = |w| burst(w, Release::Sharp).1.is_some_and(|s| s.asp > 0.0 && matches!(s.code, b'k' | b'p' | b't'));
        assert!(asp("ta") && asp("at") && asp("ka") && asp("pa"));
        assert!(!asp("atsa") && !asp("aklo"));
    }

    #[test]
    fn whispered_final_t_melts_into_breath() {
        let w = |v: &str, text: &str| {
            let mut raw = text::Raw::default();
            raw.append(text, 0);
            build(&text::to_toks(&raw), &[Prosody::NEUTRAL], &Voice::by_name(v).unwrap(), 16000.0, Release::Sharp)
        };
        let soft = |s: Vec<Seg>| s.iter().any(|s| s.asp_tau > 0.0);
        assert!(soft(w("kuiskaus", "harmaat")) && soft(w("kuiskaus", "varjot harmaa")));
        let hard = |s: Vec<Seg>| s.iter().any(|s| s.burst && (s.click > 0.0 || s.attack == 0.0));
        assert!(!hard(w("kuiskaus", "tuuli puu varpaat")) && hard(w("mies", "tuuli puu")));
        assert!(!soft(w("kuiskaus", "tuuli")) && !soft(w("mies", "harmaat")));
    }

    #[test]
    fn whispered_l_has_a_lateral_colour() {
        let lateral = |v: &str| {
            let mut raw = text::Raw::default();
            raw.append("ala", 0);
            let s = build(&text::to_toks(&raw), &[Prosody::NEUTRAL], &Voice::by_name(v).unwrap(), 16000.0, Release::Sharp);
            s.iter().any(|s| s.lateral > 0.0)
        };
        assert!(lateral("kuiskaus") && !lateral("mies"));
    }

    #[test]
    fn soft_release_for_singing() {
        for w in ["ka", "pa", "ta"] {
            let (b, next) = burst(w, Release::Soft);
            assert_eq!((b.click, b.burst_tau), (0.0, 0.0));
            assert!(next.unwrap().vowel);
        }
    }
}
