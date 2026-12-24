//! Näytteittäinen synteesi segmenteistä.

use std::f32::consts::PI;

use crate::dsp::{rosenberg_d, Bpf, Reso, Rng};
use crate::phonemes::{is_stop, Q};
use crate::prosody::Prosody;
use crate::segs::Seg;
use crate::voice::Voice;

const FRIC_GAIN: f32 = 6.0;
const ASP_GAIN: f32 = 0.6;
const PRE_EMPH: f32 = 2.0;
const WHISPER_FRIC: f32 = 1.6;
const WHISPER_PRE: f32 = 0.8;
/// Kuiskauskohinan alipäästön kerroin neutraalisti.
const WHISPER_LP: f32 = 0.45;
/// Kuiskauksessa sävelsiirto näkyy formanttien siirtona: osuus oktaavista.
const WHISPER_PITCH_FORMANT: f32 = 0.15;
/// Klusiilin purkaus on täysi tämän ajan (s) ja vaimenee sitten aikavakiolla BURST_TAU;
/// tasainen kohina koko purkauksen ajan kuulosti frikatiivilta ("ts", "kch").
const BURST_HOLD: f32 = 0.005;
const BURST_TAU: f32 = 0.005;
/// Prosodian vapinan sävelvärinän syvyys (osuus F0:sta) täydellä vapinalla.
const TREMOLO_F0: f32 = 0.04;
/// Henkäisykohinan alipäästön rajataajuus (Hz) jännittyneisyydellä 0 ja sen lasku oktaaveina
/// täysin veltossa äänessä.
const BREATH_LP_HZ: f32 = 6000.0;
const BREATH_LP_OCT: f32 = 3.0;
/// Alipäästetyn kohinan tasokorjauksen yläraja.
const BREATH_LP_COMP: f32 = 2.5;
/// Laulun vibrato: taajuus (Hz), syvyys (osuus F0:sta), alkuviive ja voimistumisaika (s).
const VIBRATO_HZ: f32 = 5.5;
const VIBRATO_DEPTH: f32 = 0.03;
const VIBRATO_DELAY: f32 = 0.18;
const VIBRATO_RAMP: f32 = 0.30;
/// Laulussa F1 pidetään vähintään tämän verran perussävelen yläpuolella (korkeat nuotit).
const SING_F1_OVER_F0: f32 = 1.15;
/// Laulajan formantti: korostus ~3 kHz:n kohdalla (F3–F5 kasautuvat), keskitaajuus (Hz,
/// kerrotaan äänen formanttiskaalalla), kaistanleveys (Hz) ja lisävahvistus huipussa (1,5 ≈ +8 dB).
const SINGER_FORMANT_HZ: f32 = 3000.0;
const SINGER_FORMANT_BW: f32 = 600.0;
const SINGER_FORMANT_GAIN: f32 = 1.5;
/// Laulun sävelliu'un aikavakio (s): sävel liukuu nuotista toiseen vokaalin alussa.
const SING_GLIDE_TAU: f32 = 0.06;
/// Kuiskattu laulu: sävel näkyy formanttisiirtona suhteessa tähän (Hz), enintään ±12 puolisäveltä.
const WHISPER_SING_REF_HZ: f32 = 220.0;
/// Nauravan puheen sykkeen taajuus (Hz).
const LAUGH_HZ: f32 = 4.5;
/// Prosodian vaihdon tasoitus (s).
const PROSODY_TAU: f32 = 0.06;
/// normalisoinnin huippu
const PEAK: f32 = 0.85;

/// Yksinapaisen tasoittimen kerroin aikavakiolle `tau` sekunteina.
fn smooth_k(tau: f32, fs: f32) -> f32 {
    1.0 - (-1.0 / (tau * fs)).exp()
}

/// Synteesin tulos: näytteet sekä näytekohtainen voimakkuuskerroin, joka kerrotaan
/// signaaliin vasta tasonormalisoinnin jälkeen.
pub struct Output {
    pub samples: Vec<f32>,
    pub gain: Vec<f32>,
}

/// Lauseen sijainti näytteinä intonaatiota varten.
struct Sentence {
    start: f32,
    /// viimeisen soinnillisen (tai frikatiivi-) segmentin loppu
    voiced_end: f32,
    /// deklinaation loppukohta
    end_ref: f32,
    question: bool,
}

fn sentences(seg: &[Seg], total: usize) -> Vec<Sentence> {
    let n = seg.last().map_or(0, |s| s.sentence + 1);
    let mut out: Vec<Sentence> = Vec::with_capacity(n);
    let mut pos = 0usize;
    let mut i = 0;
    while i < seg.len() {
        let id = seg[i].sentence;
        let start = pos;
        let mut voiced_end = None;
        let mut last_code = 0;
        while i < seg.len() && seg[i].sentence == id {
            pos += seg[i].len;
            if seg[i].av > 0.0 || seg[i].af > 0.0 {
                voiced_end = Some(pos);
            }
            last_code = seg[i].code;
            i += 1;
        }
        let end = if i == seg.len() { total } else { pos };
        out.push(Sentence {
            start: start as f32,
            voiced_end: voiced_end.unwrap_or(start) as f32,
            end_ref: voiced_end.unwrap_or(end) as f32,
            question: last_code == Q,
        });
    }
    out
}

/// Prosodian näytteittäin tasoitetut arvot.
#[derive(Clone, Copy)]
struct Smooth {
    pitch_st: f32,
    range: f32,
    gain_db: f32,
    tension: f32,
    breath: f32,
    tremolo: f32,
    jitter: f32,
    smile: f32,
    laugh: f32,
}

impl Smooth {
    fn new(p: &Prosody) -> Self {
        Smooth {
            pitch_st: p.pitch_st,
            range: p.range,
            gain_db: p.gain_db,
            tension: p.tension,
            breath: p.breath,
            tremolo: p.tremolo,
            jitter: p.jitter,
            smile: p.smile,
            laugh: p.laugh,
        }
    }

    fn toward(&mut self, p: &Prosody, k: f32) {
        self.pitch_st += k * (p.pitch_st - self.pitch_st);
        self.range += k * (p.range - self.range);
        self.gain_db += k * (p.gain_db - self.gain_db);
        self.tension += k * (p.tension - self.tension);
        self.breath += k * (p.breath - self.breath);
        self.tremolo += k * (p.tremolo - self.tremolo);
        self.jitter += k * (p.jitter - self.jitter);
        self.smile += k * (p.smile - self.smile);
        self.laugh += k * (p.laugh - self.laugh);
    }
}

pub fn synthesize(seg: &[Seg], v: &Voice, fs: f32) -> Output {
    let Some(first) = seg.first() else { return Output { samples: Vec::new(), gain: Vec::new() } };

    let mut total: usize = seg.iter().map(|s| s.len).sum();
    total += (fs / 10.0) as usize; // häntä kaiulle
    let sents = sentences(seg, total);

    let mut buf = vec![0.0f32; total];
    let mut gain = vec![1.0f32; total];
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
    let kp_sing = smooth_k(SING_GLIDE_TAU, fs);
    let mut sfb = Bpf::default(); // laulajan formantti
    let mut lat = Bpf::default(); // l:n vaimentuma
    lat.set(2050.0 * v.fscale, 800.0, fs);
    let klat = smooth_k(0.006, fs);
    let mut slat = 0.0f32;
    sfb.set(SINGER_FORMANT_HZ * v.fscale, SINGER_FORMANT_BW, fs);
    let kpr = smooth_k(PROSODY_TAU, fs);
    let mut sp = Smooth::new(&first.pro);
    let mut sst = first.st_off;
    let (mut vib_span, mut vib_start) = (usize::MAX, 0usize);

    let (mut r1, mut r2, mut r3, mut r4) = (Reso::default(), Reso::default(), Reso::default(), Reso::default());
    let mut fb = Bpf::default();
    let (mut phase, mut period_jit, mut tiltst) = (0.0f32, 1.0f32, 0.0f32);
    let (mut dc_x, mut dc_y, mut pre_y1) = (0.0f32, 0.0f32, 0.0f32);
    let (mut shim, mut wlp, mut blp, mut blp2) = (1.0f32, 0.0f32, 0.0f32, 0.0f32);

    // kuiskauksessa F1 nousee ja kaistat levenevät (avoin glottis)
    let (wf1, wbw) = if v.whisper { (100.0, 1.4) } else { (0.0, 1.0) };
    let pre = if v.whisper { WHISPER_PRE } else { PRE_EMPH };

    let (mut si, mut spos) = (0usize, 0usize);
    let mut click = 0.0f32;
    for n in 0..total {
        let s = seg.get(si);
        let nf = n as f32;
        let note = s.map_or(0.0, |s| s.note_hz);
        let singing = note > 0.0;
        let sent = &sents[s.map_or(sents.len() - 1, |s| s.sentence)];
        let (mut t_av, mut t_asp, mut t_af, mut t_f0m) = (0.0f32, 0.0f32, 0.0f32, 0.0f32);
        let mut soft = 1.0f32;
        if let Some(s) = s {
            (t_av, t_asp, t_af, t_f0m) = (s.av, s.asp, s.af, s.f0mul);
            if s.attack > 0.0 {
                // pehmeä alku: purkaus nousee kosinina, ei hyppää hiljaisuudesta
                soft = 0.5 - 0.5 * (PI * (spos as f32 / fs / s.attack).min(1.0)).cos();
                t_asp *= soft; // myös henkäys: sen hyppy kuuluu napsahduksena
            }
            if s.asp_tau > 0.0 {
                t_asp *= (-(spos as f32) / fs / s.asp_tau).exp();
            }
            if s.burst && s.burst_tau > 0.0 {
                // terävä laukeaminen: täysi voima heti, sitten nopea vaimeneminen
                t_af *= (-(spos as f32) / fs / s.burst_tau).exp();
                t_af *= soft;
                saf = t_af;
                if spos == 0 {
                    // iskun voima ei riipu näytetaajuudesta
                    click = s.click * fs / 16000.0;
                }
            } else if s.burst {
                let past = spos as f32 / fs - BURST_HOLD;
                if past > 0.0 {
                    t_af *= (-past / BURST_TAU).exp();
                }
            }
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
            sp.toward(&s.pro, kpr);
            sst += kpr * (s.st_off - sst);
            slat += klat * (s.lateral - slat);
        }
        let tension = (sp.tension * if sp.tension >= 0.0 { v.tension_up } else { v.tension_down }).clamp(-1.5, 1.5);
        if v.whisper {
            t_asp = if t_asp > 0.0 { t_asp } else { t_av * 0.8 };
            t_av = 0.0;
            if s.is_some_and(|s| is_stop(s.code)) {
                // klusiilien purkaukset erottuvat vokaalien suhinasta, jännittyneenä terävämmin
                t_af *= WHISPER_FRIC * (1.0 + 0.5 * tension).max(0.2);
            }
        }
        if sp.laugh > 0.0 && s.is_some_and(|s| s.vowel) {
            // naurava puhe: vokaali sykkii henkäyksinä
            let m = 0.5 - 0.5 * (2.0 * PI * LAUGH_HZ * nf / fs).cos();
            let dip = sp.laugh * m;
            let av0 = s.map_or(0.0, |s| s.av);
            t_av *= 1.0 - 0.6 * dip;
            t_asp = t_asp * (1.0 - 0.4 * dip) + if v.whisper { 0.0 } else { 0.35 * dip * av0 };
        }
        let trem = (v.tremolo + sp.tremolo).min(1.0);
        if trem > 0.0 {
            // vapina: hidas amplitudimodulaatio
            let tr = 1.0 - trem * 0.5 * (1.0 + (2.0 * PI * 5.5 * nf / fs).sin());
            t_av *= tr;
            t_asp *= tr;
        }
        sav += ka * (t_av - sav);
        sasp += ka * (t_asp - sasp);
        saf += ka * (t_af - saf);

        // intonaatio lauseittain: painotus + deklinaatio + lauseen loppu
        let pos = (nf - sent.start) / (sent.end_ref - sent.start).max(1.0);
        let mut into = t_f0m + 0.10 - 0.20 * pos;
        let tail = (nf - (sent.voiced_end - fs * 0.3)) / (fs * 0.3);
        if tail > 0.0 && tail <= 1.2 {
            into += if sent.question { 0.45 * tail } else { -0.12 * tail };
        }
        let mut f0t = v.f0 * (1.0 + v.range * sp.range * into);

        // luonnollisuus: hidas F0-vaeltelu ja lauseen lopun narina
        let tsec = nf / fs;
        f0t *= 1.0 + nat * 0.015 * ((2.0 * PI * 0.7 * tsec).sin() + 0.6 * (2.0 * PI * 1.9 * tsec + 1.0).sin());
        let mut cw = 0.0f32; // narinan voimakkuus 0..1
        if !sent.question && !singing {
            let cr = (nf - (sent.voiced_end - fs * 0.18)) / (fs * 0.18);
            if cr > 0.0 {
                cw = nat * cr.min(1.0);
            }
        }
        f0t *= 1.0 - 0.35 * cw;
        f0t *= ((sp.pitch_st + sst) / 12.0).exp2();
        // prosodian vapina värisyttää myös säveltä (pelko); äänen oma vapina vain voimakkuutta
        f0t *= 1.0 + TREMOLO_F0 * sp.tremolo * (2.0 * PI * 5.5 * nf / fs).sin();
        if singing {
            // laulu: nuotin sävel intonaation sijaan, viiveellä voimistuva vibrato
            let span = s.map_or(usize::MAX, |s| s.span);
            if span != vib_span {
                (vib_span, vib_start) = (span, n);
            }
            let tn = (n - vib_start) as f32 / fs;
            let depth = VIBRATO_DEPTH * ((tn - VIBRATO_DELAY) / VIBRATO_RAMP).clamp(0.0, 1.0);
            f0t = note * (1.0 + depth * (2.0 * PI * VIBRATO_HZ * tsec).sin());
        }
        sf0 += if singing { kp_sing } else { kp } * (f0t - sf0);

        // resonaattorikertoimet harvemmin
        if n % 16 == 0 {
            let mut fsc = v.fscale;
            if v.whisper {
                let mut st = sp.pitch_st + sst;
                if singing {
                    st += (12.0 * (sf0 / WHISPER_SING_REF_HZ).log2()).clamp(-12.0, 12.0);
                }
                fsc *= (st * WHISPER_PITCH_FORMANT / 12.0).exp2();
            }
            let bw = v.bwmul * (1.0 - 0.15 * tension) * (1.0 - 0.45 * slat);
            // hymy: huulten levitys nostaa formantteja (eniten F2)
            let sm = sp.smile;
            let mut f1 = sf1 * fsc * (1.0 + 0.03 * sm) + wf1;
            if singing && !v.whisper {
                f1 = f1.max(sf0 * SING_F1_OVER_F0);
            }
            r1.set(f1, 70.0 * bw * sbw1 * wbw, fs);
            r2.set(sf2 * fsc * (1.0 + 0.08 * sm), 100.0 * bw, fs);
            r3.set(sf3 * fsc * (1.0 + 0.05 * sm), 150.0 * bw, fs);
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
            period_jit = 1.0 + (v.jitter + sp.jitter + 0.15 * cw) * rng.next();
            shim = 1.0 + (0.04 * nat + 0.35 * cw) * rng2.next(); // shimmer
        }
        // jännittynyt: lyhyempi avoin vaihe ja vähemmän pehmennystä; tilt siirtyy suhteessa
        // äänen omaan arvoon, ettei se kyllästy äänillä, joiden tilt on valmiiksi suuri
        let oq = (v.oq * (1.0 - 0.3 * tension)).clamp(0.1, 0.95);
        let tilt = if tension >= 0.0 {
            v.tilt * (1.0 - 0.8 * tension)
        } else {
            v.tilt - 0.6 * tension * (0.85 - v.tilt).max(0.0)
        }
        .clamp(0.0, 0.95);
        let x = phase / oq;
        let (gk, gr) = if x < 1.0 {
            (2.0 * x - 3.0 * x * x, rosenberg_d(x)) // KLGLOTT88, Rosenberg/LF-tyyppinen
        } else {
            (0.0, 0.0)
        };
        let g = (1.0 - nat) * gk + nat * gr;
        tiltst = (1.0 - tilt) * g + tilt * tiltst;
        let nz = rng.next();
        let open = if x < 1.0 { 1.0 } else { 0.3 };
        // hengittävyys kasvaa lauseen lopussa
        let breath = (v.breath + sp.breath).clamp(0.0, 1.0);
        let br = breath * (1.0 + nat * if tail > 0.0 { 0.8 * tail.min(1.0) } else { 0.0 });
        // veltossa äänessä henkäisy on tummaa: kohina alipäästetään kahdella navalla (jyrkästi,
        // koska veltossa lähteessä ei ole diskanttia peittämässä), muuten valkoista
        let bnz = if tension < 0.0 {
            let fc = BREATH_LP_HZ * (BREATH_LP_OCT * tension).exp2();
            let k = 1.0 - (-2.0 * PI * fc / fs).exp();
            blp += k * (nz - blp);
            blp2 += k * (blp - blp2);
            blp2 * ((2.0 - k) / k).sqrt().min(BREATH_LP_COMP)
        } else {
            (blp, blp2) = (nz, nz);
            nz
        };
        let anz = if v.whisper {
            // pehmeämpi suhina; jännittyneenä alipäästö aukeaa (kirkkaampi), veltosti sulkeutuu
            let k = (WHISPER_LP * (1.2 * tension).exp2()).clamp(0.15, 0.95);
            wlp += k * (nz - wlp);
            wlp * 1.6
        } else {
            nz
        };
        let src = sav * shim * (tiltst + br * bnz * open) + sasp * ASP_GAIN * anz;

        let mut y = r4.run(r3.run(r2.run(r1.run(src + std::mem::take(&mut click)))));
        let nl = lat.run(y);
        if slat > 0.001 {
            y -= 0.75 * slat * nl;
        }
        let pe = pre * (1.0 + 0.8 * tension).max(0.0) * (1.0 - 0.6 * slat);
        let e = y + pe * (y - pre_y1); // kirkastus
        pre_y1 = y;
        y = e;
        if singing && !v.whisper {
            y += SINGER_FORMANT_GAIN * sfb.run(y);
        }

        y += saf * FRIC_GAIN * fb.run(rng.next());

        // DC-esto
        let d = y - dc_x + 0.995 * dc_y;
        dc_x = y;
        dc_y = d;
        buf[n] = d;
        gain[n] = 10f32.powf(sp.gain_db / 20.0);

        if let Some(s) = s {
            spos += 1;
            if spos >= s.len {
                si += 1;
                spos = 0;
            }
        }
    }

    // huippunormalisointi (lopullinen taso asetetaan äänekkyyden mukaan)
    let peak = buf.iter().fold(1e-9f32, |m, x| m.max(x.abs()));
    let k = PEAK / peak;
    for x in &mut buf {
        *x *= k;
    }
    Output { samples: buf, gain }
}
