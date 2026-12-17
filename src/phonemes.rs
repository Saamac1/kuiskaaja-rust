//! Suomen foneemitaulukko. Arvot ovat suuntaa-antavia miesäänelle; hienosäädä korvalla.
//! Formantit Hz, kestot ms (lyhyt äänne). Pitkä äänne = kesto * LONG_MUL_*.

pub const VOWEL: u8 = 1 << 0;
/// klusiili: sulkeuma + purkaus
pub const STOP: u8 = 1 << 1;
/// frikatiivi (s, f)
pub const FRIC: u8 = 1 << 2;
pub const NASAL: u8 = 1 << 3;
/// täryärrä
pub const TRILL: u8 = 1 << 4;
/// h: formantit lainataan naapurivokaalilta
pub const ASP: u8 = 1 << 5;
pub const PAUSE: u8 = 1 << 6;

// Sisäiset koodit: ASCII-pienaakkoset sellaisenaan, lisäksi:
/// ä
pub const AE: u8 = b'A';
/// ö
pub const OE: u8 = b'O';
/// ŋ (ng, nk)
pub const NG: u8 = b'N';
/// sanaväli
pub const SP: u8 = b' ';
/// tauko
pub const COM: u8 = b',';
/// lauseen loppu
pub const END: u8 = b'.';
/// kysymys
pub const Q: u8 = b'?';
/// huudahdus
pub const EXCL: u8 = b'!';
/// Ääntelytapahtumat (eivät ole taulukossa, segs rakentaa ne itse): `[nauru]` ja `[huokaus]`.
pub const LAUGH: u8 = b'@';
pub const SIGH: u8 = b'~';

pub const LONG_MUL_VOWEL: f32 = 1.9;
/// Suomen pitkä konsonantti on n. 2–3-kertainen lyhyeen; 1,8 kuulosti lyhyeltä ("kalloon" -> "kaloon").
pub const LONG_MUL_CONS: f32 = 2.3;

#[derive(Debug, Clone, Copy)]
pub struct Phoneme {
    pub code: u8,
    pub flags: u8,
    /// formanttikohteet
    pub f1: f32,
    pub f2: f32,
    pub f3: f32,
    /// soinnillisuus 0..1
    pub av: f32,
    /// aspiraatio (kohina kaskadin läpi) 0..1
    pub asp: f32,
    /// frikaatio (rinnakkaiskohina) 0..1
    pub af: f32,
    /// frikaatiokohinan keskitaajuus ja kaistanleveys
    pub ffc: f32,
    pub fbw: f32,
    /// ms; klusiileille sulkeuman kesto
    pub dur: f32,
    /// klusiilin purkauksen kesto ms
    pub burst: f32,
}

impl Phoneme {
    pub fn has(&self, flag: u8) -> bool {
        self.flags & flag != 0
    }
}

#[allow(clippy::too_many_arguments)]
const fn p(
    code: u8, flags: u8, f1: f32, f2: f32, f3: f32, av: f32, asp: f32, af: f32,
    ffc: f32, fbw: f32, dur: f32, burst: f32,
) -> Phoneme {
    Phoneme { code, flags, f1, f2, f3, av, asp, af, ffc, fbw, dur, burst }
}

#[rustfmt::skip]
pub const PHONEMES: &[Phoneme] = &[
    // code   flags   f1     f2      f3      av    asp   af     ffc     fbw     dur    burst
    // vokaalit
    p(b'a',  VOWEL,  700.0, 1250.0, 2600.0, 1.0,  0.0,  0.0,   0.0,    0.0,    80.0,  0.0),
    p(b'e',  VOWEL,  450.0, 2000.0, 2600.0, 1.0,  0.0,  0.0,   0.0,    0.0,    75.0,  0.0),
    p(b'i',  VOWEL,  300.0, 2300.0, 3000.0, 0.9,  0.0,  0.0,   0.0,    0.0,    70.0,  0.0),
    p(b'o',  VOWEL,  450.0,  800.0, 2600.0, 1.0,  0.0,  0.0,   0.0,    0.0,    80.0,  0.0),
    p(b'u',  VOWEL,  320.0,  700.0, 2400.0, 0.9,  0.0,  0.0,   0.0,    0.0,    75.0,  0.0),
    p(b'y',  VOWEL,  300.0, 1800.0, 2200.0, 0.9,  0.0,  0.0,   0.0,    0.0,    75.0,  0.0),
    p(AE,    VOWEL,  650.0, 1650.0, 2500.0, 1.0,  0.0,  0.0,   0.0,    0.0,    85.0,  0.0),
    p(OE,    VOWEL,  450.0, 1550.0, 2400.0, 1.0,  0.0,  0.0,   0.0,    0.0,    80.0,  0.0),
    // likvidat, puolivokaalit, nasaalit
    p(b'l',  0,      350.0, 1500.0, 2800.0, 0.75, 0.0,  0.0,   0.0,    0.0,    60.0,  0.0),
    p(b'r',  TRILL,  450.0, 1350.0, 2200.0, 0.8,  0.0,  0.0,   0.0,    0.0,    65.0,  0.0),
    p(b'v',  0,      300.0, 1100.0, 2300.0, 0.7,  0.0,  0.012, 2500.0, 2000.0, 60.0,  0.0),
    p(b'j',  0,      280.0, 2200.0, 3000.0, 0.7,  0.0,  0.0,   0.0,    0.0,    55.0,  0.0),
    p(b'm',  NASAL,  250.0, 1000.0, 2200.0, 0.5,  0.0,  0.0,   0.0,    0.0,    65.0,  0.0),
    p(b'n',  NASAL,  250.0, 1600.0, 2600.0, 0.5,  0.0,  0.0,   0.0,    0.0,    60.0,  0.0),
    p(NG,    NASAL,  250.0, 2000.0, 2600.0, 0.5,  0.0,  0.0,   0.0,    0.0,    65.0,  0.0),
    // frikatiivit
    p(b's',  FRIC,   400.0, 1700.0, 2600.0, 0.0,  0.0,  0.20,  5000.0, 2200.0, 95.0,  0.0),
    p(b'f',  FRIC,   400.0, 1100.0, 2400.0, 0.0,  0.0,  0.10,  3500.0, 4000.0, 90.0,  0.0),
    p(b'h',  ASP,      0.0,    0.0,    0.0, 0.0,  0.45, 0.0,   0.0,    0.0,    65.0,  0.0),
    // klusiilit: formantit = lokuskohteet sulkeuman ajan
    p(b'p',  STOP,   250.0,  900.0, 2200.0, 0.0,  0.0,  0.10,  1200.0, 2500.0, 70.0, 12.0),
    // t: hammasäänne, lyhyt ja heikko laajakaistainen purkaus (pitkä ja voimakas kuulosti "ts":ltä)
    p(b't',  STOP,   250.0, 1700.0, 2600.0, 0.0,  0.0,  0.045, 4000.0, 4500.0, 65.0,  6.0),
    p(b'k',  STOP,   250.0, 2000.0, 2500.0, 0.0,  0.0,  0.13,  2200.0, 1500.0, 70.0, 14.0),
    p(b'b',  STOP,   250.0,  900.0, 2200.0, 0.3,  0.0,  0.07,  1200.0, 2500.0, 60.0, 10.0),
    p(b'd',  STOP,   250.0, 1700.0, 2600.0, 0.3,  0.0,  0.035, 3500.0, 4500.0, 50.0,  5.0),
    p(b'g',  STOP,   250.0, 2000.0, 2500.0, 0.3,  0.0,  0.09,  2200.0, 1500.0, 60.0, 10.0),
    // tauot
    p(SP,    PAUSE,    0.0,    0.0,    0.0, 0.0,  0.0,  0.0,   0.0,    0.0,    25.0,  0.0),
    p(COM,   PAUSE,    0.0,    0.0,    0.0, 0.0,  0.0,  0.0,   0.0,    0.0,   160.0,  0.0),
    p(END,   PAUSE,    0.0,    0.0,    0.0, 0.0,  0.0,  0.0,   0.0,    0.0,   300.0,  0.0),
    p(Q,     PAUSE,    0.0,    0.0,    0.0, 0.0,  0.0,  0.0,   0.0,    0.0,   300.0,  0.0),
    p(EXCL,  PAUSE,    0.0,    0.0,    0.0, 0.0,  0.0,  0.0,   0.0,    0.0,   300.0,  0.0),
];

pub fn find(code: u8) -> Option<&'static Phoneme> {
    PHONEMES.iter().find(|p| p.code == code)
}

/// Ääntelytapahtuma (nauru, huokaus)?
pub fn is_event(c: u8) -> bool {
    c == LAUGH || c == SIGH
}

pub fn is_vowel(code: u8) -> bool {
    find(code).is_some_and(|p| p.has(VOWEL))
}

pub fn is_pause(code: u8) -> bool {
    matches!(code, SP | COM | END | Q | EXCL)
}

/// Lauseen päättävä tauko.
pub fn is_sentence_end(code: u8) -> bool {
    matches!(code, END | Q | EXCL)
}

pub fn is_front(code: u8) -> bool {
    matches!(code, b'i' | b'e' | b'y' | AE | OE)
}

pub fn is_stop(code: u8) -> bool {
    matches!(code, b'p' | b't' | b'k' | b'b' | b'd' | b'g')
}
