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
//! let v = kuiskaaja::Voice::by_name("kuiskaava_luuranko").unwrap();
//! let samples: Vec<i16> = kuiskaaja::say("Kuka siellä?", &v, 16000);
//! ```

mod dsp;
mod loudness;
mod numbers;
mod phonemes;
mod segs;
mod synth;
mod text;
mod voice;
pub mod wav;

pub use loudness::{loudness_lufs, normalize, LIMIT_CEILING};
pub use numbers::expand_numbers;
pub use voice::{Voice, VOICES};

/// Pienin ja suurin tuettu näytetaajuus (Hz).
pub const MIN_SAMPLE_RATE: u32 = 8000;
pub const MAX_SAMPLE_RATE: u32 = 192_000;

/// Äänekkyys, johon [`render`] ja [`say`] normalisoivat kaikki äänet (LUFS, ITU-R BS.1770).
/// Huiput rajoitetaan pehmeästi enintään [`LIMIT_CEILING`]:iin.
pub const TARGET_LUFS: f32 = -18.0;

/// Renderöi tekstin liukulukunäytteiksi (mono). Kaikki äänet normalisoidaan samaan
/// äänekkyyteen [`TARGET_LUFS`], joten kuiskaus kuuluu yhtä kovaa kuin soinnillinen ääni.
///
/// Luvut (0–999 999 999) luetaan suomeksi; muut kuin kirjaimet ja välimerkit ohitetaan.
/// Tyhjä tai pelkistä ohitettavista merkeistä koostuva teksti palauttaa tyhjän vektorin.
///
/// # Panics
/// Jos `sample_rate` ei ole välillä [`MIN_SAMPLE_RATE`]..=[`MAX_SAMPLE_RATE`].
pub fn render(text: &str, voice: &Voice, sample_rate: u32) -> Vec<f32> {
    assert!(
        (MIN_SAMPLE_RATE..=MAX_SAMPLE_RATE).contains(&sample_rate),
        "näytetaajuuden pitää olla {MIN_SAMPLE_RATE}..={MAX_SAMPLE_RATE} Hz, oli {sample_rate}"
    );
    let expanded = expand_numbers(text);
    let raw = text::to_raw(&expanded);
    let toks = text::to_toks(&raw);
    let segs = segs::build(&toks, voice, sample_rate as f32);
    let question = text::is_question(&toks);
    let mut x = synth::synthesize(&segs, voice, sample_rate as f32, question);
    normalize(&mut x, sample_rate, TARGET_LUFS);
    x
}

/// Renderöi tekstin 16-bittisiksi mononäytteiksi. Ks. [`render`].
pub fn say(text: &str, voice: &Voice, sample_rate: u32) -> Vec<i16> {
    render(text, voice, sample_rate)
        .into_iter()
        .map(|x| (x * 32767.0) as i16)
        .collect()
}
