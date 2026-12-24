//! Lauletun säkeen tasaus kuoroa varten: tavut lähemmäs samaa tasoa ja s:t pehmeämmiksi.
//!
//! Luurangon lyhyt "la" on muuten jopa 14 dB kovempi kuin sen i, ja monen laulajan yhtäaikainen s
//! kuulostaa napsahdukselta.

/// Hiljaisempi kuin tämä osa huipusta on taukoa.
const FLOOR: f32 = 0.06;
/// Osuus tasoerosta, joka poistetaan (eksponentti), ja suurin korotus.
const AMOUNT: f32 = 0.85;
const MAX_BOOST: f32 = 2.5;
/// s:n vaimennus (dB) ja raja, jonka yläpuolella kohina on s:ää.
const S_DB: f32 = 20.0;
const S_HZ: f32 = 4000.0;

/// Liukuva keskiarvo, ikkuna `w` näytettä kumpaankin suuntaan.
fn smooth(v: &[f32], w: usize) -> Vec<f32> {
    let mut sum = Vec::with_capacity(v.len() + 1);
    let mut s = 0f64;
    sum.push(s);
    for y in v {
        s += *y as f64;
        sum.push(s);
    }
    (0..v.len())
        .map(|i| {
            let (a, b) = (i.saturating_sub(w), (i + w).min(v.len()));
            ((sum[b] - sum[a]) / (b - a).max(1) as f64) as f32
        })
        .collect()
}

/// Tavut lähemmäs mediaanitasoa. Vaimennus ennakoi lyhyetkin piikit, ja vahvistus muuttuu
/// pehmeästi, joten aaltomuoto ei vääristy.
pub(crate) fn level(x: &mut [f32], fs: u32) {
    let ms = |t: usize| (fs as usize * t / 1000).max(1);
    let e: Vec<f32> = smooth(&x.iter().map(|y| y * y).collect::<Vec<_>>(), ms(12))
        .iter()
        .map(|y| y.max(0.0).sqrt())
        .collect();
    let floor = FLOOR * e.iter().fold(0f32, |a, y| a.max(*y));
    let mut loud: Vec<f32> = e.iter().copied().filter(|y| *y > floor).collect();
    if loud.is_empty() {
        return;
    }
    loud.sort_by(f32::total_cmp);
    let median = loud[loud.len() / 2];
    // 5 ms:n lohkot: pienin vahvistus naapureista (±30 ms), sitten pehmennys
    let block = ms(5);
    let mut last = 1f32;
    let gain: Vec<f32> = e
        .chunks(block)
        .map(|c| {
            let y = c.iter().fold(0f32, |a, y| a.max(*y));
            if y > floor {
                last = (median / y).powf(AMOUNT).min(MAX_BOOST);
            }
            last
        })
        .collect();
    let low: Vec<f32> = (0..gain.len())
        .map(|i| gain[i.saturating_sub(6)..(i + 7).min(gain.len())].iter().fold(f32::MAX, |a, y| a.min(*y)))
        .collect();
    let each: Vec<f32> = (0..x.len()).map(|i| low[i / block]).collect();
    let each = smooth(&smooth(&each, ms(15)), ms(12));
    x.iter_mut().zip(&each).for_each(|(y, g)| *y *= g);
}

/// Laskee tasoa, kun kohina yli 4 kHz hallitsee, 15 ms:n reunoin.
pub(crate) fn soften_s(x: &mut [f32], fs: u32) {
    let fs = fs as f32;
    let k = 1.0 - (-2.0 * std::f32::consts::PI * S_HZ / fs).exp();
    let ke = 1.0 - (-1.0 / (0.004 * fs)).exp();
    let down = 10f32.powf(-S_DB / 20.0);
    let (mut a, mut b, mut high, mut low) = (0f32, 0f32, 0f32, 0f32);
    let gain: Vec<f32> = x
        .iter()
        .map(|y| {
            a += k * (y - a);
            b += k * (a - b);
            high += ke * ((y - b).powi(2) - high);
            low += ke * (b * b - low);
            if high > 1.5 * low && high > 1e-6 { down } else { 1.0 }
        })
        .collect();
    let gain = smooth(&gain, (fs * 0.015) as usize);
    x.iter_mut().zip(&gain).for_each(|(y, g)| *y *= g);
}

#[cfg(test)]
mod tests {
    use super::*;

    fn rms(x: &[f32]) -> f32 {
        (x.iter().map(|y| y * y).sum::<f32>() / x.len() as f32).sqrt()
    }

    fn tone(hz: f32, amp: f32, n: usize) -> Vec<f32> {
        (0..n).map(|i| amp * (i as f32 * hz * std::f32::consts::TAU / 44100.0).sin()).collect()
    }

    #[test]
    fn loud_and_quiet_syllables_meet() {
        let mut x = tone(200.0, 0.8, 22050);
        x.extend(tone(200.0, 0.2, 44100));
        level(&mut x, 44100);
        let ratio = rms(&x[4410..17640]) / rms(&x[30000..60000]);
        assert!((0.8..1.5).contains(&ratio), "{ratio}");
        let mut none: Vec<f32> = vec![];
        level(&mut none, 44100);
        let mut quiet = vec![0f32; 100];
        level(&mut quiet, 44100);
        assert!(quiet.iter().all(|y| *y == 0.0));
    }

    #[test]
    fn only_hiss_is_softened() {
        let mut x = tone(300.0, 0.5, 22050);
        let was = x.clone();
        soften_s(&mut x, 44100);
        assert!((rms(&x) / rms(&was) - 1.0).abs() < 0.01);
        let mut s = tone(9000.0, 0.3, 22050);
        let was = rms(&s);
        soften_s(&mut s, 44100);
        assert!(rms(&s[2000..]) < was * 0.2);
    }
}
