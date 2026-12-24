//! kuiskaaja — pieni suomenkielinen formanttisyntetisaattori (Klatt-tyylinen).
//!
//! Rust-porttaus C-kirjastosta `puhe`. Ei riippuvuuksia, ei äänentoistoa:
//! kirjasto palauttaa näytteet ja kutsuja päättää, mitä niille tehdään.
//!
//! Rakenne:
//! ```text
//! teksti -> foneemikoodit (suomen ortografia on lähes foneettinen)   text.rs, numbers.rs
//!        -> segmentit (kohdearvot + kesto, prosodia, koartikulaatio) segs.rs
//!        -> näytteittäinen synteesi                                  synth.rs, dsp.rs
//!           glottispulssi + kohina -> 4 resonaattoria sarjassa
//!           + rinnakkainen frikaatiokohina (kaistanpäästö)
//! ```
//!
//! ```no_run
//! use kuiskaaja::{Prosody, Span, Voice};
//! let v = Voice::by_name("kuiskaava_luuranko").unwrap();
//! let samples: Vec<i16> = kuiskaaja::say("Kuka siellä?", &v, 16000);
//!
//! // Prosodia tekstin osille: ylempi taso (esim. tunnekirjasto) päättää arvot.
//! let tense = Prosody { rate: 1.15, gain_db: 4.0, tension: 0.8, accent: 0.8, ..Prosody::NEUTRAL };
//! let x: Vec<f32> = kuiskaaja::render_spans(
//!     &[Span::neutral("Minä olen vartija. "), Span::new("Älä tule lähemmäksi!", tense)],
//!     &v,
//!     16000,
//! );
//! ```

mod even;
mod dsp;
mod loudness;
mod midi;
mod numbers;
mod phonemes;
mod prosody;
mod segs;
mod song;
mod synth;
mod text;
mod voice;
pub mod wav;

use segs::Release;

pub use loudness::{loudness_lufs, normalize, LIMIT_CEILING};
pub use midi::{MidiSong, Singer, SungNote};
pub use numbers::expand_numbers;
pub use prosody::{Prosody, Span};
pub use song::{midi_hz, render_song, Note};
pub use voice::{Voice, VOICES};

/// Pienin ja suurin tuettu näytetaajuus (Hz).
pub const MIN_SAMPLE_RATE: u32 = 8000;
pub const MAX_SAMPLE_RATE: u32 = 192_000;

/// Äänekkyys, johon [`render`] ja [`say`] normalisoivat kaikki äänet (LUFS, ITU-R BS.1770).
/// Huiput rajoitetaan pehmeästi enintään [`LIMIT_CEILING`]:iin.
pub const TARGET_LUFS: f32 = -20.0;

/// Renderöi tekstin liukulukunäytteiksi (mono). Kaikki äänet normalisoidaan samaan
/// äänekkyyteen [`TARGET_LUFS`], joten kuiskaus kuuluu yhtä kovaa kuin soinnillinen ääni.
///
/// Luvut (0–999 999 999) luetaan suomeksi; muut kuin kirjaimet ja välimerkit ohitetaan.
/// Hakasulkeissa oleva teksti (`[emotion: anger]`) ohitetaan: se on varattu merkinnöille,
/// jotka ylempi taso jäsentää ja muuttaa [`Span`]eiksi. Tyhjä tai pelkistä ohitettavista
/// merkeistä koostuva teksti palauttaa tyhjän vektorin.
///
/// # Panics
/// Jos `sample_rate` ei ole välillä [`MIN_SAMPLE_RATE`]..=[`MAX_SAMPLE_RATE`].
pub fn render(text: &str, voice: &Voice, sample_rate: u32) -> Vec<f32> {
    render_spans(&[Span::neutral(text)], voice, sample_rate)
}

/// Renderöi peräkkäiset tekstin osat omilla prosodioillaan yhdeksi ilmaukseksi.
///
/// Neutraali osuus normalisoidaan [`TARGET_LUFS`]:iin ja [`Prosody::gain_db`] lisätään
/// sen päälle, joten kokonaan vihainen repliikki on oikeasti kovempi kuin neutraali.
/// Ks. [`render`].
///
/// # Panics
/// Jos `sample_rate` ei ole välillä [`MIN_SAMPLE_RATE`]..=[`MAX_SAMPLE_RATE`].
pub fn render_spans(spans: &[Span<'_>], voice: &Voice, sample_rate: u32) -> Vec<f32> {
    check_rate(sample_rate);
    let mut raw = text::Raw::default();
    for (k, sp) in spans.iter().enumerate() {
        raw.append(&expand_numbers(sp.text), k);
    }
    let prosody: Vec<Prosody> = spans.iter().map(|s| s.prosody.clamped()).collect();
    let toks = text::to_toks(&raw);
    let segs = segs::build(&toks, &prosody, voice, sample_rate as f32, Release::Sharp);
    let mut out = synth::synthesize(&segs, voice, sample_rate as f32);
    loudness::normalize_with_gain(&mut out.samples, &out.gain, sample_rate, TARGET_LUFS);
    out.samples
}

fn check_rate(sample_rate: u32) {
    assert!(
        (MIN_SAMPLE_RATE..=MAX_SAMPLE_RATE).contains(&sample_rate),
        "näytetaajuuden pitää olla {MIN_SAMPLE_RATE}..={MAX_SAMPLE_RATE} Hz, oli {sample_rate}"
    );
}

/// Renderöi laulun 16-bittisiksi mononäytteiksi. Ks. [`render_song`].
pub fn sing(notes: &[Note<'_>], tempo_bpm: f32, voice: &Voice, sample_rate: u32) -> Vec<i16> {
    to_i16(render_song(notes, tempo_bpm, voice, sample_rate))
}

/// Renderöi tekstin 16-bittisiksi mononäytteiksi. Ks. [`render`].
pub fn say(text: &str, voice: &Voice, sample_rate: u32) -> Vec<i16> {
    to_i16(render(text, voice, sample_rate))
}

/// Renderöi spanit 16-bittisiksi mononäytteiksi. Ks. [`render_spans`].
pub fn say_spans(spans: &[Span<'_>], voice: &Voice, sample_rate: u32) -> Vec<i16> {
    to_i16(render_spans(spans, voice, sample_rate))
}

fn to_i16(x: Vec<f32>) -> Vec<i16> {
    x.into_iter().map(|x| (x * 32767.0) as i16).collect()
}
