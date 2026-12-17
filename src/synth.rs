//! Näytteittäinen synteesi segmenteistä.

use std::f32::consts::PI;

use crate::dsp::{rosenberg_d, Bpf, Reso, Rng};
use crate::phonemes::is_stop;
use crate::segs::Seg;
use crate::voice::Voice;

const FRIC_GAIN: f32 = 6.0;
const ASP_GAIN: f32 = 0.6;
const PRE_EMPH: f32 = 2.0;
const WHISPER_FRIC: f32 = 1.6;
const WHISPER_PRE: f32 = 0.8;
/// normalisoinnin huippu
const PEAK: f32 = 0.85;

/// Yksinapaisen tasoittimen kerroin aikavakiolle `tau` sekunteina.
fn smooth_k(tau: f32, fs: f32) -> f32 {
    1.0 - (-1.0 / (tau * fs)).exp()
}

pub fn synthesize(seg: &[Seg], v: &Voice, fs: f32, question: bool) -> Vec<f32> {
    let Some(first) = seg.first() else { return Vec::new() };

    let mut total = 0usize;
    let mut last_voiced_end = 0usize;
    for s in seg {
        total += s.len;
        if s.av > 0.0 || s.af > 0.0 {
            last_voiced_end = total;
        }
    }
    total += (fs / 10.0) as usize; // häntä kaiulle
    let end_ref = if last_voiced_end > 0 { last_voiced_end } else { total } as f32;
    let lve = last_voiced_end as f32;

    let mut buf = vec![0.0f32; total];
    let mut rng = Rng::new(0x1234_5678);
    let mut rng2 = Rng::new(0x9E37_79B9);
    let nat = v.natural;

    // tasoitetut parametrit
    let (mut sf1, mut sf2, mut sf3) = (first.f1, first.f2, first.f3);
    let (mut sav, mut sasp, mut saf, mut sf0, mut sbw1) = (0.0f32, 0.0f32, 0.0f32, v.f0, 1.0f32);
    let mut kf = smooth_k(first.tau, fs); // formantit, segmenttikohtainen
    let mut kf_seg = 0usize;
    let ka = smooth_k(0.004, fs); // amplitudit ~4 ms
    let kp = smooth_k(0.040, fs); // F0 ~40 ms

    let (mut r1, mut r2, mut r3, mut r4) = (Reso::default(), Reso::default(), Reso::default(), Reso::default());
    let mut fb = Bpf::default();
    let (mut phase, mut period_jit, mut tiltst) = (0.0f32, 1.0f32, 0.0f32);
    let (mut dc_x, mut dc_y, mut pre_y1) = (0.0f32, 0.0f32, 0.0f32);
    let (mut shim, mut wlp) = (1.0f32, 0.0f32);

    // kuiskauksessa F1 nousee ja kaistat levenevät (avoin glottis)
    let (wf1, wbw) = if v.whisper { (100.0, 1.4) } else { (0.0, 1.0) };
    let pre = if v.whisper { WHISPER_PRE } else { PRE_EMPH };

    let (mut si, mut spos) = (0usize, 0usize);
    for (n, out) in buf.iter_mut().enumerate() {
        let s = seg.get(si);
        let nf = n as f32;
        let (mut t_av, mut t_asp, mut t_af, mut t_f0m) = (0.0f32, 0.0f32, 0.0f32, 0.0f32);
        if let Some(s) = s {
            (t_av, t_asp, t_af, t_f0m) = (s.av, s.asp, s.af, s.f0mul);
            if si != kf_seg {
                kf = smooth_k(s.tau, fs);
                kf_seg = si;
            }
            if s.trill {
                // täryärrä: amplitudimodulaatio ~28 Hz
                let tt = spos as f32 / fs;
                t_av *= 0.25 + 0.75 * (0.5 + 0.5 * (2.0 * PI * 28.0 * tt).cos());
            }
            sf1 += kf * (s.f1 - sf1);
            sf2 += kf * (s.f2 - sf2);
            sf3 += kf * (s.f3 - sf3);
            sbw1 += ka * ((if s.nasal { 2.0 } else { 1.0 }) - sbw1);
        }
        if v.whisper {
            t_asp = if t_asp > 0.0 { t_asp } else { t_av * 0.8 };
            t_av = 0.0;
            if s.is_some_and(|s| is_stop(s.code)) {
                t_af *= WHISPER_FRIC; // klusiilien purkaukset erottuvat vokaalien suhinasta
            }
        }
        if v.tremolo > 0.0 {
            // vapina: hidas amplitudimodulaatio
            let tr = 1.0 - v.tremolo * 0.5 * (1.0 + (2.0 * PI * 5.5 * nf / fs).sin());
            t_av *= tr;
            t_asp *= tr;
        }
        sav += ka * (t_av - sav);
        sasp += ka * (t_asp - sasp);
        saf += ka * (t_af - saf);

        // intonaatio: painotus + deklinaatio + lauseen loppu
        let pos = nf / end_ref;
        let mut into = t_f0m + 0.10 - 0.20 * pos;
        let tail = (nf - (lve - fs * 0.3)) / (fs * 0.3);
        if tail > 0.0 && tail <= 1.2 {
            into += if question { 0.45 * tail } else { -0.12 * tail };
        }
        let mut f0t = v.f0 * (1.0 + v.range * into);

        // luonnollisuus: hidas F0-vaeltelu ja lauseen lopun narina
        let tsec = nf / fs;
        f0t *= 1.0 + nat * 0.015 * ((2.0 * PI * 0.7 * tsec).sin() + 0.6 * (2.0 * PI * 1.9 * tsec + 1.0).sin());
        let mut cw = 0.0f32; // narinan voimakkuus 0..1
        if !question {
            let cr = (nf - (lve - fs * 0.18)) / (fs * 0.18);
            if cr > 0.0 {
                cw = nat * cr.min(1.0);
            }
        }
        f0t *= 1.0 - 0.35 * cw;
        sf0 += kp * (f0t - sf0);

        // resonaattorikertoimet harvemmin
        if n % 16 == 0 {
            let (fsc, bw) = (v.fscale, v.bwmul);
            r1.set(sf1 * fsc + wf1, 70.0 * bw * sbw1 * wbw, fs);
            r2.set(sf2 * fsc, 100.0 * bw, fs);
            r3.set(sf3 * fsc, 150.0 * bw, fs);
            r4.set(3500.0 * fsc, 250.0 * bw, fs);
            if let Some(s) = s.filter(|s| s.ffc > 0.0) {
                fb.set(s.ffc * (0.5 + 0.5 * fsc), s.fbw, fs);
            }
        }

        // glottislähde. Kohinageneraattoria kutsutaan myös kuiskatessa, jotta
        // kohinasarja pysyy samana äänestä riippumatta.
        phase += sf0 * period_jit / fs;
        if phase >= 1.0 {
            phase -= 1.0;
            period_jit = 1.0 + (v.jitter + 0.15 * cw) * rng.next();
            shim = 1.0 + (0.04 * nat + 0.35 * cw) * rng2.next(); // shimmer
        }
        let x = phase / v.oq;
        let (gk, gr) = if x < 1.0 {
            (2.0 * x - 3.0 * x * x, rosenberg_d(x)) // KLGLOTT88, Rosenberg/LF-tyyppinen
        } else {
            (0.0, 0.0)
        };
        let g = (1.0 - nat) * gk + nat * gr;
        tiltst = (1.0 - v.tilt) * g + v.tilt * tiltst;
        let nz = rng.next();
        let open = if x < 1.0 { 1.0 } else { 0.3 };
        // hengittävyys kasvaa lauseen lopussa
        let br = v.breath * (1.0 + nat * if tail > 0.0 { 0.8 * tail.min(1.0) } else { 0.0 });
        let anz = if v.whisper {
            wlp += 0.45 * (nz - wlp); // pehmeämpi suhina
            wlp * 1.6
        } else {
            nz
        };
        let src = sav * shim * (tiltst + br * nz * open) + sasp * ASP_GAIN * anz;

        let mut y = r4.run(r3.run(r2.run(r1.run(src))));
        let e = y + pre * (y - pre_y1); // kirkastus
        pre_y1 = y;
        y = e;

        y += saf * FRIC_GAIN * fb.run(rng.next());

        // DC-esto
        let d = y - dc_x + 0.995 * dc_y;
        dc_x = y;
        dc_y = d;
        *out = d;

        if let Some(s) = s {
            spos += 1;
            if spos >= s.len {
                si += 1;
                spos = 0;
            }
        }
    }

    // normalisointi
    let peak = buf.iter().fold(1e-9f32, |m, x| m.max(x.abs()));
    let gain = PEAK / peak;
    for x in &mut buf {
        *x *= gain;
    }
    buf
}
