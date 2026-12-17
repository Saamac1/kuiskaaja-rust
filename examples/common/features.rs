//! Puheen akustiset piirteet tunteiden mittaamiseen. Ei riippuvuuksia.
//!
//! Kaikki piirteet lasketaan aktiivisilta kehyksiltä (energia enintään 35 dB alle huipun),
//! 32 ms ikkuna, 10 ms askel.

#![allow(dead_code)]

use std::f32::consts::PI;

const HOP_S: f32 = 0.010;
const WIN_S: f32 = 0.032;
const ACTIVE_DB: f32 = 35.0;
/// Vähintään näin pitkä hiljainen jakso lasketaan tauoksi (s).
const MIN_PAUSE_S: f32 = 0.08;

#[derive(Debug, Clone, Copy)]
pub struct Features {
    /// puheen kesto ensimmäisestä viimeiseen aktiiviseen kehykseen (s)
    pub dur: f32,
    /// taukojen yhteiskesto (s), vain ≥ 80 ms tauot
    pub pause: f32,
    /// äänekkyys (LUFS)
    pub lufs: f32,
    /// alpha ratio: energia 1–5 kHz vs 50–1000 Hz (dB); suurempi = kirkkaampi, jännittyneempi
    pub alpha: f32,
    /// Hammarberg-indeksi: suurin taso 0–2 kHz miinus suurin 2–5 kHz (dB); pienempi = kirkkaampi
    pub hammarberg: f32,
    /// tavujen alkujen terävyys: puheen sisäisten 20 ms:n energianousujen 90. persentiili (dB)
    pub onset: f32,
    /// äänekkyyden vaihtelu: aktiivisten kehysten energian keskihajonta (dB)
    pub dynamics: f32,
    /// verhokäyrän 5–6 Hz modulaatiohuipun suhde ympäristöön 3–8 Hz (vapina)
    pub tremolo: f32,
    /// soinnillisten kehysten osuus (autokorrelaatio > 0,6)
    pub voiced: f32,
    /// mediaani-F0 puolisävelinä suhteessa 100 Hz:iin (None, jos soinnillista ei ole)
    pub f0_st: Option<f32>,
    /// F0:n vaihteluväli 10.–90. persentiili (puolisävelet)
    pub f0_range: Option<f32>,
}

fn fft(re: &mut [f32], im: &mut [f32]) {
    let n = re.len();
    let mut j = 0;
    for i in 1..n {
        let mut bit = n >> 1;
        while j & bit != 0 {
            j ^= bit;
            bit >>= 1;
        }
        j |= bit;
        if i < j {
            re.swap(i, j);
            im.swap(i, j);
        }
    }
    let mut len = 2;
    while len <= n {
        let ang = -2.0 * PI / len as f32;
        for start in (0..n).step_by(len) {
            for k in 0..len / 2 {
                let (s, c) = (ang * k as f32).sin_cos();
                let (a, b) = (start + k, start + k + len / 2);
                let (tr, ti) = (re[b] * c - im[b] * s, re[b] * s + im[b] * c);
                re[b] = re[a] - tr;
                im[b] = im[a] - ti;
                re[a] += tr;
                im[a] += ti;
            }
        }
        len <<= 1;
    }
}

fn percentile(v: &mut [f32], p: f32) -> f32 {
    v.sort_by(f32::total_cmp);
    v[((v.len() - 1) as f32 * p).round() as usize]
}

fn db(x: f32) -> f32 {
    10.0 * x.max(1e-12).log10()
}

pub fn analyze(x: &[f32], fs: u32) -> Features {
    analyze_opts(x, fs, true)
}

/// Kuten [`analyze`], mutta `f0 = false` ohittaa hitaan perussävelen seurannan.
pub fn analyze_opts(x: &[f32], fs: u32, f0: bool) -> Features {
    let fsf = fs as f32;
    let hop = (HOP_S * fsf) as usize;
    let win = (WIN_S * fsf) as usize;
    let nfft = win.next_power_of_two();
    let hann: Vec<f32> = (0..win).map(|i| 0.5 - 0.5 * (2.0 * PI * i as f32 / win as f32).cos()).collect();
    let nframes = if x.len() > win { (x.len() - win) / hop + 1 } else { 0 };

    let energy: Vec<f32> = (0..nframes)
        .map(|f| db(x[f * hop..f * hop + win].iter().map(|v| v * v).sum::<f32>() / win as f32))
        .collect();
    let max_e = energy.iter().copied().fold(f32::MIN, f32::max);
    let active: Vec<bool> = energy.iter().map(|&e| e > max_e - ACTIVE_DB).collect();
    let first = active.iter().position(|&a| a).unwrap_or(0);
    let last = active.iter().rposition(|&a| a).unwrap_or(0);
    let dur = (last + 1 - first) as f32 * HOP_S;

    // tauot
    let min_run = (MIN_PAUSE_S / HOP_S) as usize;
    let (mut pause_frames, mut run) = (0usize, 0usize);
    for &a in &active[first..=last] {
        if a {
            if run >= min_run {
                pause_frames += run;
            }
            run = 0;
        } else {
            run += 1;
        }
    }
    let pause = pause_frames as f32 * HOP_S;

    // pitkän aikavälin spektri aktiivisista kehyksistä
    let mut ltas = vec![0.0f32; nfft / 2];
    let (mut re, mut im) = (vec![0.0f32; nfft], vec![0.0f32; nfft]);
    for f in (first..=last).filter(|&f| active[f]) {
        re.fill(0.0);
        im.fill(0.0);
        for i in 0..win {
            re[i] = x[f * hop + i] * hann[i];
        }
        fft(&mut re, &mut im);
        for (k, l) in ltas.iter_mut().enumerate() {
            *l += re[k] * re[k] + im[k] * im[k];
        }
    }
    let bin = |hz: f32| ((hz / fsf * nfft as f32) as usize).min(nfft / 2 - 1);
    let band = |lo: f32, hi: f32| ltas[bin(lo)..bin(hi)].iter().sum::<f32>();
    let band_max = |lo: f32, hi: f32| ltas[bin(lo)..bin(hi)].iter().copied().fold(0.0, f32::max);
    let hi_edge = 5000.0f32.min(fsf * 0.45);
    let alpha = db(band(1000.0, hi_edge)) - db(band(50.0, 1000.0));
    let hammarberg = db(band_max(0.0, 2000.0)) - db(band_max(2000.0, hi_edge));

    // alkujen terävyys ja dynamiikka
    // vain puheen sisäiset nousut (molemmat kehykset aktiivisia): tavujen alut, ei hiljaisuudesta nousua
    let mut rises: Vec<f32> = (first + 2..=last)
        .filter(|&f| active[f] && active[f - 2])
        .map(|f| energy[f] - energy[f - 2])
        .collect();
    let onset = if rises.is_empty() { 0.0 } else { percentile(&mut rises, 0.9) };
    let act_e: Vec<f32> = (first..=last).filter(|&f| active[f]).map(|f| energy[f]).collect();
    let mean_e = act_e.iter().sum::<f32>() / act_e.len().max(1) as f32;
    let dynamics = (act_e.iter().map(|e| (e - mean_e).powi(2)).sum::<f32>() / act_e.len().max(1) as f32).sqrt();

    // vapina: verhokäyrän modulaatiospektri (näytteet 100 Hz)
    let env: Vec<f32> = (first..=last).map(|f| 10f32.powf(energy[f] / 20.0)).collect();
    let env_mean = env.iter().sum::<f32>() / env.len().max(1) as f32;
    let m = (env.len() * 4).next_power_of_two();
    let (mut er, mut ei) = (vec![0.0f32; m], vec![0.0f32; m]);
    for (i, e) in env.iter().enumerate() {
        er[i] = e - env_mean;
    }
    fft(&mut er, &mut ei);
    let mod_rate = 1.0 / HOP_S;
    let mbin = |hz: f32| (hz / mod_rate * m as f32) as usize;
    let mpow = |lo: f32, hi: f32| {
        let (a, b) = (mbin(lo), mbin(hi).max(mbin(lo) + 1));
        (a..b).map(|k| er[k] * er[k] + ei[k] * ei[k]).sum::<f32>() / (b - a) as f32
    };
    let tremolo = mpow(5.0, 6.0) / (0.5 * (mpow(3.0, 4.5) + mpow(6.5, 8.0))).max(1e-12);

    // F0 ja soinnillisuus autokorrelaatiolla (40 ms ikkuna)
    let aw = (0.040 * fsf) as usize;
    let (lag_lo, lag_hi) = ((fsf / 600.0) as usize, (fsf / 50.0) as usize);
    let mut f0s = Vec::new();
    let mut nact = 0;
    for f in (first..=last).filter(|&f| f0 && active[f]) {
        let s = f * hop;
        if s + aw + lag_hi > x.len() {
            break;
        }
        nact += 1;
        let w = &x[s..s + aw + lag_hi];
        let e0: f32 = w[..aw].iter().map(|v| v * v).sum();
        let rs: Vec<f32> = (lag_lo..lag_hi)
            .map(|l| {
                let c: f32 = (0..aw).step_by(2).map(|i| w[i] * w[i + l]).sum();
                let el: f32 = w[l..l + aw].iter().step_by(2).map(|v| v * v).sum();
                c / (0.5 * e0 * el).sqrt().max(1e-12)
            })
            .collect();
        let best = rs.iter().copied().fold(0.0f32, f32::max);
        // oktaavivirheiden välttämiseksi lyhin viive, jonka paikallinen huippu on lähes yhtä korkea
        let lag = (1..rs.len() - 1)
            .find(|&k| rs[k] >= 0.9 * best && rs[k] >= rs[k - 1] && rs[k] >= rs[k + 1])
            .map_or(0, |k| k + lag_lo);
        if best > 0.6 && lag > 0 {
            f0s.push(12.0 * (fsf / lag as f32 / 100.0).log2());
        }
    }
    let voiced = f0s.len() as f32 / nact.max(1) as f32;
    let (f0_st, f0_range) = if f0s.len() >= 20 && voiced > 0.15 {
        let med = percentile(&mut f0s, 0.5);
        let range = percentile(&mut f0s, 0.9) - percentile(&mut f0s, 0.1);
        (Some(med), Some(range))
    } else {
        (None, None)
    };

    Features {
        dur,
        pause,
        lufs: kuiskaaja::loudness_lufs(x, fs).unwrap_or(-70.0),
        alpha,
        hammarberg,
        onset,
        dynamics,
        tremolo,
        voiced,
        f0_st,
        f0_range,
    }
}

/// Lukee 16-bittisen PCM-mono-WAVin.
pub fn read_wav(path: &str) -> Result<(Vec<f32>, u32), String> {
    let b = std::fs::read(path).map_err(|e| format!("{path}: {e}"))?;
    if b.len() < 12 || &b[0..4] != b"RIFF" || &b[8..12] != b"WAVE" {
        return Err(format!("{path}: ei WAV-tiedosto"));
    }
    let (mut i, mut fs, mut fmt_ok) = (12, 0u32, false);
    while i + 8 <= b.len() {
        let id = &b[i..i + 4];
        let len = u32::from_le_bytes(b[i + 4..i + 8].try_into().unwrap()) as usize;
        let body = &b[i + 8..(i + 8 + len).min(b.len())];
        if id == b"fmt " && body.len() >= 16 {
            let (fmt, ch, bits) = (
                u16::from_le_bytes([body[0], body[1]]),
                u16::from_le_bytes([body[2], body[3]]),
                u16::from_le_bytes([body[14], body[15]]),
            );
            fs = u32::from_le_bytes(body[4..8].try_into().unwrap());
            fmt_ok = fmt == 1 && ch == 1 && bits == 16;
        } else if id == b"data" {
            if !fmt_ok {
                return Err(format!("{path}: vain 16-bittinen PCM-mono tuetaan"));
            }
            let x = body.as_chunks::<2>().0.iter().map(|c| i16::from_le_bytes(*c) as f32 / 32768.0).collect();
            return Ok((x, fs));
        }
        i += 8 + len + (len & 1);
    }
    Err(format!("{path}: data-lohko puuttuu"))
}
