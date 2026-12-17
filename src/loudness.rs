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

/// Rajoittimen katto (−1 dBFS): ulostulo ei koskaan ylitä tätä.
pub const LIMIT_CEILING: f32 = 0.89;
/// Rajoittimen etukatselu ja vahvistuksen lasku (s): vahvistus alkaa laskea ennen huippua.
const LIMIT_ATTACK_S: f32 = 0.003;
/// Vahvistuksen palautuminen huipun jälkeen (s).
const LIMIT_RELEASE_S: f32 = 0.080;

/// Huippurajoitin: laskee koko signaalin vahvistusta pehmeästi huippujen kohdalla
/// (etukatselu ~3 ms, palautuminen ~80 ms), joten aaltomuoto ei vääristy. Aiempi
/// näytekohtainen tanh-rajoitin säröi kovissa kohdissa (esim. vihan +5 dB).
/// Signaali, jonka huiput ovat katon alla, palautetaan sellaisenaan.
pub(crate) fn limit(x: &mut [f32], sample_rate: u32) {
    let req: Vec<f32> = x.iter().map(|v| if v.abs() > LIMIT_CEILING { LIMIT_CEILING / v.abs() } else { 1.0 }).collect();
    if req.iter().all(|&g| g >= 1.0) {
        return;
    }
    let fs = sample_rate as f32;
    let a = ((LIMIT_ATTACK_S * fs) as usize).max(1);
    let n = x.len();

    // liukuva minimi ikkunassa [i - a, i + a] (monotoninen jono, O(n))
    let mut m = vec![1.0f32; n];
    let mut q: std::collections::VecDeque<usize> = std::collections::VecDeque::new();
    let mut next = 0;
    for (i, mi) in m.iter_mut().enumerate() {
        while next < n && next <= i + a {
            while q.back().is_some_and(|&b| req[b] >= req[next]) {
                q.pop_back();
            }
            q.push_back(next);
            next += 1;
        }
        while q.front().is_some_and(|&f| f + a < i) {
            q.pop_front();
        }
        *mi = req[*q.front().unwrap()];
    }

    // pehmennys: taaksepäin (lasku ennen huippua) ja eteenpäin (palautuminen);
    // kumpikin pitää vahvistuksen enintään vaaditulla tasolla
    let ka = 1.0 - (-1.0 / (LIMIT_ATTACK_S * 0.5 * fs)).exp();
    let kr = 1.0 - (-1.0 / (LIMIT_RELEASE_S * fs)).exp();
    // käytännössä palautunut vahvistus pyöristetään ykköseksi, ettei kaukainen signaali muutu
    let up = |g: f32, k: f32| {
        let v = g + k * (1.0 - g);
        if v > 1.0 - 1e-6 { 1.0 } else { v }
    };
    let mut g = m;
    for i in (0..n.saturating_sub(1)).rev() {
        g[i] = g[i].min(up(g[i + 1], ka));
    }
    for i in 1..n {
        g[i] = g[i].min(up(g[i - 1], kr));
    }
    for (v, gi) in x.iter_mut().zip(&g) {
        *v = (*v * gi).clamp(-LIMIT_CEILING, LIMIT_CEILING);
    }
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
        *v *= g * gain.get(i).copied().unwrap_or(1.0);
    }
    limit(x, sample_rate);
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
    fn limiter_bounds_peaks_without_distortion() {
        let fs = 16000;
        // hiljainen osa + kova purske: purske rajoittuu, hiljainen osa ei muutu
        let mut x = sine(440.0, 0.5, fs, 0.5);
        x.extend(sine(440.0, 2.0, fs, 0.2));
        x.extend(sine(440.0, 0.5, fs, 0.5));
        let orig = x.clone();
        limit(&mut x, fs);
        assert!(x.iter().all(|v| v.abs() <= LIMIT_CEILING));
        assert_eq!(&x[..4000], &orig[..4000], "kaukana purskeesta ei muutosta");
        // vahvistus muuttuu pehmeästi: näytekohtainen vahvistus ei hyppää
        let max_jump = (0..x.len() - 1)
            .filter(|&i| orig[i].abs() > 0.3 && orig[i + 1].abs() > 0.3)
            .map(|i| (x[i + 1] / orig[i + 1] - x[i] / orig[i]).abs())
            .fold(0.0f32, f32::max);
        assert!(max_jump < 0.05, "vahvistus hyppää {max_jump}");
        // sinin muoto säilyy purskeessa (ei litistymistä): huippu ~ katto, ei tasaista kattoa
        let at_ceiling = x.iter().filter(|v| v.abs() > LIMIT_CEILING * 0.999).count();
        assert!(at_ceiling < 200, "{at_ceiling} näytettä katossa");
    }

    #[test]
    fn limiter_passes_quiet_signal() {
        let mut x = sine(440.0, 0.8, 16000, 0.5);
        let orig = x.clone();
        limit(&mut x, 16000);
        assert_eq!(x, orig);
    }
}
