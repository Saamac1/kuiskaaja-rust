//! Mittaa tunteiden vaikutuksen: cargo run --release --example emotions
use kuiskaaja::{loudness_lufs, render_spans, Prosody, Span, Voice};

#[path = "../src/emotion.rs"]
#[allow(dead_code)]
mod emotion;

fn main() {
    let text = "Minä olen tämän luurankoluolan vartija. Älä tule lähemmäksi!";
    let fs = 16000;
    println!("{:20} {:8} {:>6} {:>6} {:>7} {:>6}", "ääni", "tunne", "kesto", "LUFS", ">knee%", "ZCR");
    for vn in ["mies", "kuiskaava_luuranko", "luurankovahti", "kertoja"] {
        let v = Voice::by_name(vn).unwrap();
        for e in emotion::EMOTIONS {
            let name = e.name;
            let x = render_spans(&[Span::new(text, e.prosody(v.whisper))], &v, fs);
            let l = loudness_lufs(&x, fs).unwrap();
            let knee = x.iter().filter(|s| s.abs() > 0.8).count() as f32 / x.len() as f32 * 100.0;
            let zcr = x.windows(2).filter(|w| (w[0] >= 0.0) != (w[1] >= 0.0)).count() as f32 / x.len() as f32 * fs as f32 / 2.0;
            println!("{vn:20} {name:8} {:6.2} {l:6.1} {knee:7.3} {zcr:6.0}", x.len() as f32 / fs as f32);
        }
    }
    let _ = Prosody::NEUTRAL;
}
