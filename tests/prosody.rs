//! Prosodian säätimet: neutraali ei muuta mitään, jokainen säädin tekee sen mitä lupaa.

use kuiskaaja::{loudness_lufs, render, render_spans, say, say_spans, Prosody, Span, Voice, VOICES, TARGET_LUFS};

const FS: u32 = 16000;
const TEXT: &str = "Minä olen tämän luurankoluolan vartija. Älä tule lähemmäksi!";

fn voice(name: &str) -> Voice {
    Voice::by_name(name).unwrap()
}

fn whole(p: Prosody, v: &Voice) -> Vec<f32> {
    render_spans(&[Span::new(TEXT, p)], v, FS)
}

/// Mediaaniperussävel autokorrelaatiolla (vain selvästi jaksolliset kehykset).
fn median_f0(x: &[f32]) -> f32 {
    let frame = 800;
    let mut f0s = Vec::new();
    for w in x.chunks_exact(frame * 2) {
        let e0: f32 = w[..frame].iter().map(|v| v * v).sum();
        if e0 / (frame as f32) < 0.003 {
            continue;
        }
        let (mut best, mut lag) = (0.0f32, 0);
        for l in (FS as usize / 600)..(FS as usize / 50) {
            let c: f32 = (0..frame).map(|i| w[i] * w[i + l]).sum();
            let el: f32 = w[l..l + frame].iter().map(|v| v * v).sum();
            let r = c / (e0 * el).sqrt().max(1e-9);
            if r > best {
                (best, lag) = (r, l);
            }
        }
        if best > 0.7 {
            f0s.push(FS as f32 / lag as f32);
        }
    }
    f0s.sort_by(f32::total_cmp);
    f0s[f0s.len() / 2]
}

fn zero_crossings(x: &[f32]) -> f32 {
    x.windows(2).filter(|w| (w[0] >= 0.0) != (w[1] >= 0.0)).count() as f32 / x.len() as f32
}

#[test]
fn neutral_spans_equal_plain_text() {
    for v in VOICES {
        let split = [
            Span::neutral("Minä olen tämän "),
            Span::neutral("luurankoluolan vartija. "),
            Span::neutral("Älä tule lähemmäksi!"),
        ];
        assert_eq!(say_spans(&split, v, FS), say(TEXT, v, FS), "{}", v.name);
    }
}

#[test]
fn tags_in_plain_text_are_silent() {
    let v = voice("kuiskaava_luuranko");
    assert_eq!(
        say("Minä olen vartija. [emotion: anger]Älä tule!", &v, FS),
        say("Minä olen vartija. Älä tule!", &v, FS)
    );
}

#[test]
fn gain_survives_normalization() {
    for v in VOICES {
        for db in [-6.0, 4.0] {
            let l = loudness_lufs(&whole(Prosody { gain_db: db, ..Prosody::NEUTRAL }, v), FS).unwrap();
            // ylöspäin huippurajoitin voi syödä hieman (mitattu enintään ~0,6 dB, ks. examples/headroom)
            let tol = if db > 0.0 { 1.0 } else { 0.1 };
            assert!((l - (TARGET_LUFS + db)).abs() < tol, "{} {db:+} dB: {l:.2} LUFS", v.name);
        }
    }
}

#[test]
fn rate_and_pauses_change_duration() {
    let v = voice("kuiskaava_luuranko");
    let base = whole(Prosody::NEUTRAL, &v).len() as f32;
    let fast = whole(Prosody { rate: 1.5, ..Prosody::NEUTRAL }, &v).len() as f32;
    let long_pauses = whole(Prosody { pause_mul: 3.0, ..Prosody::NEUTRAL }, &v).len() as f32;
    assert!(fast < base * 0.75, "{fast} vs {base}");
    assert!(long_pauses > base * 1.1, "{long_pauses} vs {base}");
}

#[test]
fn pitch_moves_f0_of_voiced_voice() {
    let v = voice("mies");
    let f0 = median_f0(&whole(Prosody::NEUTRAL, &v));
    let up = median_f0(&whole(Prosody { pitch_st: 7.0, ..Prosody::NEUTRAL }, &v));
    let ratio = up / f0;
    // 7 puolisäveltä = ×1,498
    assert!((ratio - 1.498).abs() < 0.12, "{f0:.0} -> {up:.0} Hz (×{ratio:.2})");
}

#[test]
fn tension_brightens_whisper() {
    for name in ["kuiskaava_luuranko", "kertoja", "luurankojattilainen"] {
        let v = voice(name);
        let lax = zero_crossings(&whole(Prosody { tension: -1.0, ..Prosody::NEUTRAL }, &v));
        let tense = zero_crossings(&whole(Prosody { tension: 1.0, ..Prosody::NEUTRAL }, &v));
        assert!(tense > lax * 1.05, "{name}: {lax:.3} -> {tense:.3}");
    }
}

#[test]
fn extreme_values_are_clamped_and_finite() {
    let wild = Prosody {
        pitch_st: 99.0,
        range: -5.0,
        rate: 100.0,
        gain_db: 99.0,
        tension: f32::NAN,
        breath: 9.0,
        tremolo: 9.0,
        jitter: 9.0,
        pause_mul: -1.0,
        accent: f32::INFINITY,
        staccato: 7.0,
        hesitate: -3.0,
        drag: 5.0,
        bounce: f32::NAN,
        smile: 9.0,
        laugh: 9.0,
    };
    for v in VOICES {
        let x = render_spans(&[Span::neutral("Hei "), Span::new("sinä!", wild)], v, FS);
        assert!(!x.is_empty() && x.iter().all(|s| s.is_finite() && s.abs() <= 1.0), "{}", v.name);
    }
}

#[test]
fn span_boundary_has_no_click() {
    // Prosodia vaihtuu pehmeästi: suurin näyte-ero ei kasva rajalla.
    for v in [voice("mies"), voice("kuiskaava_luuranko")] {
        let angry = Prosody { pitch_st: 6.0, gain_db: 6.0, tension: 1.0, ..Prosody::NEUTRAL };
        let x = render_spans(&[Span::neutral("aaaa"), Span::new("aaaa", angry)], &v, FS);
        let calm = render_spans(&[Span::new("aaaaaaaa", angry)], &v, FS);
        let max_step = |y: &[f32]| y.windows(2).map(|w| (w[1] - w[0]).abs()).fold(0.0f32, f32::max);
        assert!(max_step(&x) <= max_step(&calm) * 1.2, "{}: {} vs {}", v.name, max_step(&x), max_step(&calm));
    }
}

#[test]
fn staccato_separates_words() {
    for v in [voice("mies"), voice("luurankovahti")] {
        let base = whole(Prosody::NEUTRAL, &v).len() as f32;
        let st = whole(Prosody { staccato: 1.0, ..Prosody::NEUTRAL }, &v).len() as f32;
        // 7 sanaväliä × 220 ms / nopeus + loppuvokaalien pidennys
        let added = (st - base) / FS as f32;
        assert!(added > 7.0 * 0.22 / v.speed * 0.9, "{}: +{added:.2} s", v.name);
    }
}

#[test]
fn plain_render_is_neutral() {
    let v = voice("luurankovahti");
    assert_eq!(render(TEXT, &v, FS), whole(Prosody::NEUTRAL, &v));
}
