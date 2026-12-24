//! Kuoro valmiin soitinraidan päälle (stereo-WAV, 44,1 kHz).
//!
//! cargo run --release --example luurankokuoro -- kuoro.txt soittimet.wav ulos.wav [laulun taso dB] [tasaa] [kuiva]
//! `kuiva` jättää kuoron kaiun pois.
//! `tasaa` tuo säkeen tavut samalle tasolle ja pehmentää s:t (luurangon lyhyt "la" on muuten jopa 14 dB kovempi kuin sen i).
//!
//! Kuorotiedoston rivit (kentät sarkaimin): V = laulaja (ääni, väylä, henkäys, nopeus, dB, pan, sentit, ms),
//! P = säe (alku s, dB, sitten tavu;sävel;kesto s), S = puhe (alku s, dB, teksti). P ja S kuuluvat edelliselle V:lle.
//! Jokainen säe renderöidään omalle paikalleen, joten ajoitus ei liu'u. Kirjoittaa myös ulos-kuoro.wav.
use kuiskaaja::{render, render_song, Note, Prosody, Voice};
use std::io::Write;
const FS: u32 = 44100;
struct Verb { c: Vec<(Vec<f32>, usize, f32)>, a: Vec<(Vec<f32>, usize)> }
impl Verb {
    fn new(sp: usize) -> Self {
        Verb { c: [1116,1188,1277,1356,1422,1491,1557,1617].iter().map(|n| (vec![0.; n + sp], 0, 0.)).collect(),
               a: [556,441,341,225].iter().map(|n| (vec![0.; n + sp], 0)).collect() }
    }
    fn run(&mut self, x: f32) -> f32 {
        let mut y = 0.;
        for (b, p, l) in &mut self.c { let o = b[*p]; *l = o * 0.65 + *l * 0.35; b[*p] = x + *l * 0.94; *p = (*p + 1) % b.len(); y += o; }
        for (b, p) in &mut self.a { let o = b[*p]; b[*p] = y + o * 0.5; y = o - y; *p = (*p + 1) % b.len(); }
        y
    }
}
/// Säkeen tavut lähemmäs mediaanitasoa: vaimennus ennakoi lyhyetkin piikit (liukuva minimi ±30 ms), korotus on
/// enintään 8 dB. Vahvistus muuttuu pehmeästi, joten aaltomuoto ei vääristy.
fn even(x: &mut [f32]) {
    let smooth = |v: &[f32], w: usize| -> Vec<f32> {
        let mut c = vec![0f64; v.len() + 1];
        for (i, y) in v.iter().enumerate() { c[i + 1] = c[i] + *y as f64; }
        (0..v.len()).map(|i| { let (a, b) = (i.saturating_sub(w), (i + w).min(v.len())); ((c[b] - c[a]) / (b - a) as f64) as f32 }).collect()
    };
    let ms = |t: usize| FS as usize * t / 1000;
    let e: Vec<f32> = smooth(&x.iter().map(|y| y * y).collect::<Vec<_>>(), ms(12)).iter().map(|y| y.max(0.).sqrt()).collect();
    let top = e.iter().fold(0f32, |a, y| a.max(*y));
    let mut o: Vec<f32> = e.iter().copied().filter(|y| *y > 0.06 * top).collect();
    if o.is_empty() { return; }
    o.sort_by(f32::total_cmp);
    let m = o[o.len() / 2];
    // 5 ms:n lohkot: minimi naapureista, sitten pehmennys
    let b = ms(5);
    let mut last = 1f32;
    let g: Vec<f32> = e.chunks(b).map(|c| { let y = c.iter().fold(0f32, |a, y| a.max(*y)); if y > 0.06 * top { last = (m / y).powf(0.85).min(2.5) } last }).collect();
    let g: Vec<f32> = (0..g.len()).map(|i| g[i.saturating_sub(6)..(i + 7).min(g.len())].iter().fold(9f32, |a, y| a.min(*y))).collect();
    let g = smooth(&smooth(&(0..x.len()).map(|i| g[i / b]).collect::<Vec<_>>(), ms(15)), ms(12));
    for (y, g) in x.iter_mut().zip(&g) { *y *= g; }
}
/// Pehmentää s:t: kun kohina yli 4 kHz hallitsee, taso laskee `db` desibeliä 15 ms:n reunoin.
fn deess(x: &mut [f32], db: f32) {
    let k = 1. - (-2. * std::f32::consts::PI * 4000. / FS as f32).exp();
    let (mut a, mut b, mut eh, mut el) = (0f32, 0f32, 0f32, 0f32);
    let ke = 1. - (-1. / (0.004 * FS as f32)).exp();
    let t: Vec<f32> = x.iter().map(|y| {
        a += k * (y - a); b += k * (a - b);
        eh += ke * ((y - b).powi(2) - eh); el += ke * (b * b - el);
        if eh > 1.5 * el && eh > 1e-6 { 10f32.powf(-db / 20.) } else { 1. }
    }).collect();
    let w = FS as usize * 15 / 1000;
    let mut c = vec![0f64; t.len() + 1];
    for (i, y) in t.iter().enumerate() { c[i + 1] = c[i] + *y as f64; }
    for (i, y) in x.iter_mut().enumerate() { let (p, q) = (i.saturating_sub(w), (i + w).min(t.len())); *y *= ((c[q] - c[p]) / (q - p) as f64) as f32; }
}
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let tasaa = a.iter().skip(4).any(|s| s == "tasaa");
    let wet = if a.iter().skip(4).any(|s| s == "kuiva") { 0. } else { 1.4 };
    let db: f32 = a.get(3).map_or(0., |s| s.parse().unwrap());
    let raw = std::fs::read(&a[1]).unwrap();
    let d = raw.windows(4).position(|w| w == b"data").unwrap() + 8;
    let mut mix: Vec<[f32; 2]> = raw[d..].chunks_exact(4).map(|c| [i16::from_le_bytes([c[0], c[1]]) as f32 / 32768., i16::from_le_bytes([c[2], c[3]]) as f32 / 32768.]).collect();
    let mut dry = vec![[0f32; 2]; mix.len()];
    let text = std::fs::read_to_string(&a[0]).unwrap();
    let f = |s: &str| s.parse::<f32>().unwrap();
    let mut v = Voice::default();
    let (mut vdb, mut pan, mut cents, mut ms) = (0., 0., 0., 0.);
    let rows: Vec<Vec<&str>> = text.lines().map(|l| l.split('\t').collect()).collect();
    let len = |c: &[&str]| c[3..].iter().map(|q| f(q.split(';').nth(2).unwrap())).sum::<f32>();
    for (k, c) in rows.iter().enumerate() {
        if c[0] == "V" {
            v = Voice::by_name(c[1]).unwrap(); v.fscale *= f(c[2]); v.breath *= f(c[3]); v.speed *= f(c[4]);
            (vdb, pan, cents, ms) = (f(c[5]), f(c[6]), f(c[7]), f(c[8])); continue;
        }
        let (mut x, lead) = if c[0] == "S" { (render(c[3], &v, FS), 0.) } else {
            let mut n: Vec<Note> = c[3..].iter().map(|q| { let p: Vec<&str> = q.split(';').collect(); Note { text: p[0], pitch: Some(f(p[1]) + cents / 100.), beats: f(p[2]), prosody: Prosody { tension: 0.3, ..Prosody::NEUTRAL } } }).collect();
            // viimeinen tavu soi 0,1 s nuotin yli: lyhennetään, jos sama laulaja jatkaa heti
            if let Some(o) = rows.get(k + 1).filter(|o| o[0] == "P") {
                let over = (f(c[1]) + len(c) + 0.1 - f(o[1])).clamp(0., 0.1);
                let e = n.last_mut().unwrap(); e.beats = (e.beats - over).max(0.06);
            }
            (render_song(&n, 60., &v, FS), 0.25)
        };
        if c[0] == "P" { let w: f32 = c[3..].iter().map(|q| f(q.split(';').nth(2).unwrap())).sum(); let o = x.len() as f32 / FS as f32 - 0.25 - w; if o > 0.13 { eprintln!("ylitys {:.0} ms {} {}", o * 1000., v.name, c[3..].iter().map(|q| q.split(';').next().unwrap()).collect::<String>()); } }
        if tasaa && c[0] == "P" { even(&mut x); if !v.whisper { deess(&mut x, 20.); } }
        let off = ((f(c[1]) - lead + ms / 1000.) * FS as f32) as i64;
        let g = 10f32.powf((vdb + f(c[2])) / 20.);
        let (gl, gr) = (((1. - pan) / 2f32).sqrt() * g, ((1. + pan) / 2f32).sqrt() * g);
        for (i, y) in x.iter().enumerate() { let j = i as i64 + off; if j >= 0 && (j as usize) < dry.len() { dry[j as usize][0] += y * gl; dry[j as usize][1] += y * gr; } }
    }
    let (mut vl, mut vr) = (Verb::new(0), Verb::new(23));
    let g = 10f32.powf(db / 20.);
    let mut stem = vec![];
    for (m, x) in mix.iter_mut().zip(&dry) {
        let e = (x[0] + x[1]) * 0.012;
        let (a, b) = (g * (x[0] + vl.run(e) * wet), g * (x[1] + vr.run(e) * wet));
        stem.push([a, b]); m[0] += a; m[1] += b;
    }
    let pk = mix.iter().flatten().fold(0f32, |a, x| a.max(x.abs()));
    println!("huippu {pk:.2}");
    let k = 0.89 / pk;
    for (name, buf) in [(a[2].clone(), &mix), (a[2].replace(".wav", "-kuoro.wav"), &stem)] {
        let mut f = std::io::BufWriter::new(std::fs::File::create(name).unwrap());
        let n = buf.len() as u32 * 4;
        f.write_all(b"RIFF").unwrap(); f.write_all(&(36 + n).to_le_bytes()).unwrap(); f.write_all(b"WAVEfmt \x10\0\0\0\x01\0\x02\0").unwrap();
        f.write_all(&FS.to_le_bytes()).unwrap(); f.write_all(&(FS * 4).to_le_bytes()).unwrap(); f.write_all(b"\x04\0\x10\0data").unwrap(); f.write_all(&n.to_le_bytes()).unwrap();
        for x in buf.iter().flatten() { f.write_all(&((x * k * 32767.).clamp(-32768., 32767.) as i16).to_le_bytes()).unwrap(); }
    }
}
