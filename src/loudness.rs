//! Äänekkyyden mittaus (ITU-R BS.1770-4, LUFS) ja tasonormalisointi pehmeällä rajoittimella.
//!
//! K-painotus korostaa korvan herkkiä taajuuksia (~+4 dB yli 1,5 kHz), joten kohinaiset
//! kuiskaukset ja soinnilliset äänet saadaan kuulumaan yhtä kovaa, vaikka niiden
//! huippu- ja RMS-tasot eroavat.

use std::f64::consts::PI;

/// Kaksinapainen IIR-suodin (direct form I), f64.
struct Biquad {
    b: [f64; 3],
    a: [f64; 2],
    x: [f64; 2],
    y: [f64; 2],
}

impl Biquad {
    fn run(&mut self, x: f64) -> f64 {
        let y = self.b[0] * x + self.b[1] * self.x[0] + self.b[2] * self.x[1]
            - self.a[0] * self.y[0]
            - self.a[1] * self.y[1];
        self.x = [x, self.x[0]];
        self.y = [y, self.y[0]];
        y
    }
}

/// K-painotuksen kaksi vaihetta mille tahansa näytetaajuudelle (kertoimet kuten libebur128).
fn k_weighting(fs: f64) -> [Biquad; 2] {
    // 1: korkea hylly (pään akustinen vaikutus)
    let (f0, g, q) = (1681.974450955533, 3.999843853973347, 0.7071752369554196);
    let k = (PI * f0 / fs).tan();
    let vh = 10f64.powf(g / 20.0);
    let vb = vh.powf(0.4996667741545416);
    let a0 = 1.0 + k / q + k * k;
    let shelf = Biquad {
        b: [(vh + vb * k / q + k * k) / a0, 2.0 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0],
        a: [2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0],
        x: [0.0; 2],
        y: [0.0; 2],
    };
    // 2: ylipäästö (RLB)
    let (f0, q) = (38.13547087602444, 0.5003270373238773);
    let k = (PI * f0 / fs).tan();
    let a0 = 1.0 + k / q + k * k;
    let hp = Biquad {
        b: [1.0, -2.0, 1.0],
        a: [2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0],
        x: [0.0; 2],
        y: [0.0; 2],
    };
    [shelf, hp]
}

/// Mono-signaalin integroitu äänekkyys LUFS-yksikössä (BS.1770-4: 400 ms lohkot 75 %
/// limityksellä, absoluuttinen portti -70 LUFS, suhteellinen portti -10 LU).
/// Palauttaa `None`, jos signaali on hiljaista.
pub fn loudness_lufs(x: &[f32], sample_rate: u32) -> Option<f32> {
    let fs = sample_rate as f64;
    let [mut s1, mut s2] = k_weighting(fs);
    let sq: Vec<f64> = x
        .iter()
        .map(|&v| {
            let y = s2.run(s1.run(v as f64));
            y * y
        })
        .collect();

    let block = ((0.4 * fs) as usize).clamp(1, sq.len().max(1));
    let step = (block / 4).max(1);
    let mut z = Vec::new();
    let mut start = 0;
    while start + block <= sq.len() {
        z.push(sq[start..start + block].iter().sum::<f64>() / block as f64);
        start += step;
    }
    if z.is_empty() {
        return None;
    }

    let lufs = |ms: f64| -0.691 + 10.0 * ms.log10();
    let gated_mean = |thr: f64| {
        let kept: Vec<f64> = z.iter().copied().filter(|&m| m > 0.0 && lufs(m) > thr).collect();
        (!kept.is_empty()).then(|| kept.iter().sum::<f64>() / kept.len() as f64)
    };
    let abs_mean = gated_mean(-70.0)?;
    let rel_mean = gated_mean(lufs(abs_mean) - 10.0)?;
    Some(lufs(rel_mean) as f32)
}

/// Rajoittimen kynnys: tätä hiljaisemmat näytteet menevät läpi muuttumattomina.
const LIMIT_KNEE: f32 = 0.8;
/// Rajoittimen katto: ulostulo ei koskaan ylitä tätä.
pub const LIMIT_CEILING: f32 = 0.98;

/// Pehmeä rajoitin: lineaarinen kynnykseen asti, siitä tanh-käyrällä kattoa kohti.
fn soft_limit(x: f32) -> f32 {
    let a = x.abs();
    if a <= LIMIT_KNEE {
        return x;
    }
    let room = LIMIT_CEILING - LIMIT_KNEE;
    (LIMIT_KNEE + room * ((a - LIMIT_KNEE) / room).tanh()).copysign(x)
}

/// Skaalaa signaalin kohdeäänekkyyteen ja rajoittaa huiput. Hiljainen signaali palautetaan sellaisenaan.
pub fn normalize(x: &mut [f32], sample_rate: u32, target_lufs: f32) {
    normalize_with_gain(x, &[], sample_rate, target_lufs);
}

/// Kuten [`normalize`], mutta äänekkyys mitataan ilman `gain`-kertoimia ja ne kerrotaan
/// mukaan vasta sen jälkeen, joten esim. vihaisen kohdan +4 dB säilyy. Tyhjä `gain` = 1.
pub(crate) fn normalize_with_gain(x: &mut [f32], gain: &[f32], sample_rate: u32, target_lufs: f32) {
    let Some(l) = loudness_lufs(x, sample_rate) else { return };
    let g = 10f32.powf((target_lufs - l) / 20.0);
    for (i, v) in x.iter_mut().enumerate() {
        *v = soft_limit(*v * g * gain.get(i).copied().unwrap_or(1.0));
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sine(f: f32, amp: f32, fs: u32, secs: f32) -> Vec<f32> {
        (0..(fs as f32 * secs) as usize)
            .map(|n| amp * (2.0 * std::f32::consts::PI * f * n as f32 / fs as f32).sin())
            .collect()
    }

    #[test]
    fn reference_tone() {
        // BS.1770: 1 kHz sini, huippu 0 dBFS, mono -> -3,01 LUFS
        for fs in [16000, 44100, 48000] {
            let l = loudness_lufs(&sine(1000.0, 1.0, fs, 3.0), fs).unwrap();
            assert!((l + 3.01).abs() < 0.1, "{fs}: {l}");
        }
    }

    #[test]
    fn level_scales() {
        let a = loudness_lufs(&sine(1000.0, 1.0, 48000, 2.0), 48000).unwrap();
        let b = loudness_lufs(&sine(1000.0, 0.1, 48000, 2.0), 48000).unwrap();
        assert!((a - b - 20.0).abs() < 0.05);
    }

    #[test]
    fn silence_is_none() {
        assert!(loudness_lufs(&[0.0; 16000], 16000).is_none());
        assert!(loudness_lufs(&[], 16000).is_none());
    }

    #[test]
    fn limiter_is_bounded_and_monotonic() {
        let mut prev = 0.0;
        for i in 0..=1000 {
            let y = soft_limit(i as f32 / 100.0);
            assert!(y >= prev && y <= LIMIT_CEILING);
            prev = y;
        }
        assert_eq!(soft_limit(0.5), 0.5);
        assert_eq!(soft_limit(-3.0), -soft_limit(3.0));
    }
}
