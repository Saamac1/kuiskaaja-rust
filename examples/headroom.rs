//! Kuinka paljon rajoitin syö tunteiden voimakkuutta: cargo run --release --example headroom
use kuiskaaja::{loudness_lufs, render_spans, Prosody, Span, VOICES, TARGET_LUFS};

fn main() {
    let text = "Minä olen tämän luurankoluolan vartija. Älä tule lähemmäksi!";
    let fs = 16000;
    for db in [0.0f32, 2.5, 4.0, 5.4] {
        let (mut worst, mut wname, mut sum) = (0.0f32, "", 0.0f32);
        for v in VOICES {
            let x = render_spans(&[Span::new(text, Prosody { gain_db: db, ..Prosody::NEUTRAL })], v, fs);
            let lost = TARGET_LUFS + db - loudness_lufs(&x, fs).unwrap();
            sum += lost;
            if lost > worst {
                (worst, wname) = (lost, v.name);
            }
        }
        println!("taso {TARGET_LUFS} LUFS, +{db} dB: rajoitin vie keskimäärin {:.2} dB, enintään {worst:.2} dB ({wname})", sum / VOICES.len() as f32);
    }
}
