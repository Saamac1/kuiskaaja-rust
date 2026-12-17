//! Jokainen esiasetusääni renderöidään ja tuloksesta tarkistetaan perusominaisuudet.

use kuiskaaja::{loudness_lufs, render, say, Voice, LIMIT_CEILING, TARGET_LUFS, VOICES};

const FS: u32 = 16000;
const TEXT: &str = "Kuka siellä? Huoneessa on 150 luurankoa, ja kengät hukassa.";

fn rms(x: &[f32]) -> f32 {
    (x.iter().map(|v| v * v).sum::<f32>() / x.len() as f32).sqrt()
}

/// Autokorrelaation huippu perussävelen alueella (60–400 Hz), normalisoituna 0..1.
/// Soinnillisella äänellä selvä huippu, kuiskauksella matala.
fn periodicity(x: &[f32], fs: u32) -> f32 {
    let frame = (fs as usize) / 20; // 50 ms
    let (lo, hi) = (fs as usize / 400, fs as usize / 60);
    let mut best = Vec::new();
    for w in x.chunks_exact(frame * 2) {
        if rms(w) < 0.05 {
            continue; // hiljaiset kohdat pois
        }
        let e0: f32 = w[..frame].iter().map(|v| v * v).sum();
        let peak = (lo..hi)
            .map(|lag| {
                let c: f32 = (0..frame).map(|i| w[i] * w[i + lag]).sum();
                let el: f32 = w[lag..lag + frame].iter().map(|v| v * v).sum();
                c / (e0 * el).sqrt().max(1e-9)
            })
            .fold(0.0f32, f32::max);
        best.push(peak);
    }
    best.sort_by(f32::total_cmp);
    best[best.len() / 2] // mediaani
}

#[test]
fn every_voice_renders_sound() {
    for v in VOICES {
        let x = render(TEXT, v, FS);
        let secs = x.len() as f32 / FS as f32;
        assert!(x.iter().all(|s| s.is_finite()), "{}: ei-äärellisiä näytteitä", v.name);
        let peak = x.iter().fold(0.0f32, |m, s| m.max(s.abs()));
        assert!(peak <= LIMIT_CEILING, "{}: huippu {peak}", v.name);
        assert!(rms(&x) > 0.03, "{}: liian hiljainen, rms {}", v.name, rms(&x));
        assert!((2.0..12.0).contains(&secs), "{}: kesto {secs} s", v.name);
    }
}

#[test]
fn every_voice_is_equally_loud() {
    for fs in [16000, 48000] {
        for v in VOICES {
            for text in [TEXT, "Tervetuloa luolaan.", "Hei!"] {
                let l = loudness_lufs(&render(text, v, fs), fs).unwrap();
                assert!((l - TARGET_LUFS).abs() < 0.1, "{} @ {fs} '{text}': {l:.2} LUFS", v.name);
            }
        }
    }
}

#[test]
fn every_voice_is_deterministic() {
    for v in VOICES {
        assert_eq!(say(TEXT, v, FS), say(TEXT, v, FS), "{}", v.name);
    }
}

#[test]
fn voices_differ_from_each_other() {
    let outs: Vec<_> = VOICES.iter().map(|v| say(TEXT, v, FS)).collect();
    for i in 0..outs.len() {
        for j in i + 1..outs.len() {
            assert_ne!(outs[i], outs[j], "{} == {}", VOICES[i].name, VOICES[j].name);
        }
    }
}

#[test]
fn slower_voice_is_longer() {
    for v in VOICES {
        let mut slow = *v;
        slow.speed *= 0.5;
        let (a, b) = (say(TEXT, v, FS).len(), say(TEXT, &slow, FS).len());
        assert!(b as f32 > a as f32 * 1.6, "{}: {a} -> {b}", v.name);
    }
}

#[test]
fn whisper_voices_are_aperiodic() {
    for v in VOICES {
        let p = periodicity(&render(TEXT, v, FS), FS);
        // Mitattu porttaushetkellä: kuiskaukset 0,27–0,40, puhtaat soinnilliset 0,89–0,93,
        // karhea luuranko (jitter 0,08) 0,49 — se on tarkoituksella epävakaa, joten ei tarkisteta.
        if v.whisper {
            assert!(p < 0.45, "{}: kuiskaus liian jaksollinen ({p:.2})", v.name);
        } else if v.jitter <= 0.02 {
            assert!(p > 0.8, "{}: soinnillinen ääni ei jaksollinen ({p:.2})", v.name);
        }
    }
}

#[test]
fn every_voice_works_at_other_sample_rates() {
    for v in VOICES {
        for fs in [8000, 22050, 44100, 48000] {
            let x = render("Tervetuloa luolaan.", v, fs);
            assert!(!x.is_empty() && x.iter().all(|s| s.is_finite()), "{} @ {fs}", v.name);
        }
    }
}

#[test]
fn by_name_finds_every_voice() {
    for v in VOICES {
        assert_eq!(Voice::by_name(v.name).as_ref(), Some(v));
    }
    assert!(Voice::by_name("olematon").is_none());
}
