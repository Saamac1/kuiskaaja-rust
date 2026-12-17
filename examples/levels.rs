//! Tulostaa jokaisen äänen äänekkyyden (LUFS) ja huipputason: cargo run --example levels ["teksti"]
use kuiskaaja::{loudness_lufs, render, VOICES};
fn main() {
    let text = std::env::args().nth(1).unwrap_or("Kuka siellä? Huoneessa on 150 luurankoa, ja kengät hukassa.".into());
    for fs in [16000u32, 48000] {
        println!("{fs} Hz\n{:22} {:>7} {:>7} {:>8}", "ääni", "LUFS", "huippu", "huippu-L");
        for v in VOICES {
            let x = render(&text, v, fs);
            let l = loudness_lufs(&x, fs).unwrap();
            let p = 20.0 * x.iter().fold(0f32, |m, s| m.max(s.abs())).log10();
            println!("{:22} {l:7.1} {p:7.1} {:8.1}", v.name, p - l);
        }
    }
}
