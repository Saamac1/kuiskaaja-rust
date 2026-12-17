//! Ääniesiasetukset.

/// Äänen parametrit. Omia ääniä voi tehdä kopioimalla esiasetuksen ja muuttamalla kenttiä.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Voice {
    pub name: &'static str,
    /// perussävel Hz
    pub f0: f32,
    /// formanttien skaalaus ("suun koko")
    pub fscale: f32,
    /// hengittävyys 0..1
    pub breath: f32,
    /// puhenopeus, 1 = normaali
    pub speed: f32,
    /// intonaation vaihteluväli, 1 = normaali
    pub range: f32,
    /// kaistanleveyskerroin
    pub bwmul: f32,
    /// äänilähteen pehmennys 0..0.95
    pub tilt: f32,
    /// perussävelen satunnaisvaihtelu 0..0.1
    pub jitter: f32,
    /// glottiksen avoimen vaiheen osuus 0.3..0.8
    pub oq: f32,
    /// pelkkä kohinalähde
    pub whisper: bool,
    /// luonnollisuus 0..1: 0 = retro, 1 = prosodia + koartikulaatio + parempi lähde
    pub natural: f32,
    /// vapina 0..1 (~5,5 Hz amplitudimodulaatio), 0 = pois
    pub tremolo: f32,
    /// Äänikohtaiset kertoimet prosodian jännittyneisyydelle (`Prosody::tension`) erikseen
    /// jännitettäessä (`tension > 0`) ja rentoutettaessa (`< 0`), jotta sama jännittyneisyys
    /// muuttaa kirkkautta yhtä paljon kaikilla äänillä. Äänet reagoivat suuntiin eri tavoin
    /// (esim. lapsi kirkastuu paljon mutta tummuu vähän). Kalibroitu mittaamalla:
    /// `cargo run --release --example tune -- calibrate`.
    pub tension_up: f32,
    pub tension_down: f32,
}

#[allow(clippy::too_many_arguments)]
const fn v(
    name: &'static str,
    f0: f32,
    fscale: f32,
    breath: f32,
    speed: f32,
    range: f32,
    bwmul: f32,
    tilt: f32,
    jitter: f32,
    oq: f32,
    whisper: bool,
    natural: f32,
    tremolo: f32,
    tension_up: f32,
    tension_down: f32,
) -> Voice {
    Voice { name, f0, fscale, breath, speed, range, bwmul, tilt, jitter, oq, whisper, natural, tremolo, tension_up, tension_down }
}

/// Esiasetukset.
pub const VOICES: &[Voice] = &[
    //  name                   f0    fscale breath speed range bwmul tilt  jitter oq    whisper natural tremolo up    down
    v("mies",                  110.0, 1.00, 0.03, 1.00, 1.0, 1.0,  0.30, 0.010, 0.60, false, 1.0, 0.00, 1.50, 0.80),
    v("nainen",                205.0, 1.17, 0.12, 1.05, 1.4, 1.3,  0.70, 0.010, 0.70, false, 1.0, 0.00, 1.00, 1.10),
    v("lapsi",                 290.0, 1.35, 0.08, 1.10, 1.6, 1.4,  0.65, 0.010, 0.65, false, 1.0, 0.00, 0.30, 1.00),
    v("kuiskaus",              110.0, 1.05, 0.60, 0.95, 0.0, 1.3,  0.50, 0.000, 0.60, true,  0.8, 0.00, 1.00, 1.10),
    v("luuranko",               72.0, 0.92, 0.25, 0.85, 0.6, 0.8,  0.30, 0.080, 0.40, false, 0.0, 0.00, 1.60, 1.30),
    v("kuiskaava_luuranko",     72.0, 0.92, 0.60, 0.78, 0.6, 0.8,  0.30, 0.080, 0.40, true,  1.0, 0.00, 1.20, 1.10),
    v("kuiskaus_selkea",       110.0, 1.05, 0.60, 0.75, 0.0, 1.0,  0.50, 0.000, 0.60, true,  1.0, 0.00, 0.90, 0.90),
    // kuiskaavat luurangot (kuiskaus_selkea-pohja)
    v("luurankovahti",         110.0, 0.98, 0.60, 0.80, 0.0, 0.9,  0.50, 0.000, 0.60, true,  1.0, 0.00, 1.10, 1.00),
    v("luurankonoita",         110.0, 1.18, 0.60, 0.72, 0.0, 1.0,  0.50, 0.000, 0.60, true,  1.0, 0.35, 0.80, 0.80),
    v("vanha_luuranko",        110.0, 1.00, 0.60, 0.62, 0.0, 1.2,  0.50, 0.000, 0.60, true,  1.0, 0.50, 1.20, 1.20),
    v("pikkuluuranko",         110.0, 1.45, 0.60, 0.95, 0.0, 0.70, 0.50, 0.000, 0.60, true,  1.0, 0.00, 0.60, 0.90),
    v("luurankojattilainen",   110.0, 0.85, 0.60, 0.68, 0.0, 0.8,  0.50, 0.000, 0.60, true,  1.0, 0.15, 1.30, 1.30),
    v("kertoja",               110.0, 1.00, 0.60, 0.90, 0.0, 1.0,  0.50, 0.000, 0.60, true,  1.0, 0.00, 1.30, 0.90),
    v("robotti",               100.0, 1.00, 0.00, 0.95, 0.0, 0.9,  0.20, 0.000, 0.50, false, 0.0, 0.00, 1.60, 0.90),
];

impl Voice {
    /// Hakee esiasetuksen nimellä.
    pub fn by_name(name: &str) -> Option<Voice> {
        VOICES.iter().find(|v| v.name == name).copied()
    }

    /// Esiasetusten nimet.
    pub fn names() -> impl Iterator<Item = &'static str> {
        VOICES.iter().map(|v| v.name)
    }
}

impl Default for Voice {
    fn default() -> Self {
        VOICES[0]
    }
}
