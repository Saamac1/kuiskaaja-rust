//! Gaudete laulettuna: kuiskaajan äänet kuorona soitinraidan päälle.
//! gaudete-laulu soittimet.wav ulos.wav [laulun taso dB]
use kuiskaaja::{render_song, Note, Prosody, Voice};
use std::io::Write;
const FS: u32 = 44100;
const E8: f32 = 0.15; // kahdeksasosa sekunteina (neljäsosa = 200)
const DUR: [f32; 21] = [4.,4.,4.,2.,2.,4.,2.,4.,2.,4.,4.,4.,4.,6.,2.,4.,2.,4.,2.,4.,8.];
const PARTS: [[f32; 21]; 4] = [
    [69.,69.,67.,69.,71.,72.,72.,71.,69.,67.,67.,67.,69.,71.,69.,67.,69.,71.,69.,67.,69.],
    [64.,64.,64.,64.,67.,67.,67.,67.,64.,64.,64.,64.,64.,67.,64.,64.,62.,67.,62.,64.,64.],
    [57.,60.,59.,60.,62.,64.,64.,62.,60.,59.,59.,59.,60.,62.,60.,59.,57.,55.,57.,59.,57.],
    [57.,57.,52.,57.,55.,48.,48.,55.,57.,52.,52.,52.,57.,55.,57.,52.,54.,55.,54.,52.,45.],
];
const REFR: &str = " gau de te| gau de te| kris tus| est| na tus| eks| ma ri a| vir gi ne| gau de te";
const VN: [f32; 26] = [69.,69.,67.,69.,72.,71.,69., 69.,65.,64.,65.,62.,62., 62.,62.,65.,62.,65.,67.,69., 72.,69.,71.,72.,69.,69.];
const VD: [f32; 26] = [2.,2.,2.,2.,2.,2.,4., 2.,2.,2.,2.,4.,4., 2.,2.,2.,2.,2.,2.,4., 2.,2.,2.,2.,4.,4.];
// latina suomalaisittain äännettynä
const VERSE: [&str; 4] = [
    " tem pus| a dest| gra tsi e| hok| kvod| op ta ba mus| kar mi na| le ti tsi e| de vo te| red da mus",
    " de us| ho mo| fak tus| est| na tu ra| mi ran te| mun dus| re no va tus| est| a| kris to| reg nan te",
    " e tse ki e lis| por ta| klau sa| per tran si tur| un de| luks| est| o or ta| sa lus| in ve ni tur",
    " er go| nos tra| kon tsi o| psal lat| jam| in| lus tro| be ne di kat| do mi no| sa lus| re gi| nos tro",
];
fn syl(s: &str) -> Vec<String> {
    let mut o = vec![];
    for w in s.split('|') {
        for (i, t) in w.split_whitespace().enumerate() { o.push(if i == 0 { format!(" {t}") } else { t.into() }); }
    }
    o
}
struct Singer { v: Voice, part: usize, tr: f32, verses: [bool; 4], db: f32, pan: f32, cents: f32, ms: f32 }
fn voice(n: &str, fscale: f32, breath: f32) -> Voice { let mut v = Voice::by_name(n).unwrap(); v.fscale *= fscale; v.breath *= breath; v.speed *= std::env::var("NOPEUS").map_or(1.5, |s| s.parse().unwrap()); v }
struct Verb { c: Vec<(Vec<f32>, usize, f32)>, a: Vec<(Vec<f32>, usize)> }
impl Verb {
    fn new(sp: usize) -> Self {
        Verb { c: [1116,1188,1277,1356,1422,1491,1557,1617].iter().map(|n| (vec![0.; n + sp], 0, 0.)).collect(),
               a: [556,441,341,225].iter().map(|n| (vec![0.; n + sp], 0)).collect() }
    }
    fn run(&mut self, x: f32) -> f32 {
        let mut y = 0.;
        for (b, p, l) in &mut self.c { let o = b[*p]; *l = o * 0.65 + *l * 0.35; b[*p] = x + *l * 0.92; *p = (*p + 1) % b.len(); y += o; }
        for (b, p) in &mut self.a { let o = b[*p]; b[*p] = y + o * 0.5; y = o - y; *p = (*p + 1) % b.len(); }
        y
    }
}
/// Viimeisen tavun häntä (s), joka soi nuotin yli: lyhennetään nuottia, ettei laulaja laula seuraavan säkeen päälle.
const TAIL_S: f32 = 0.1;
/// Tasaa säkeen tavut: mediaanitasoa kovemmista kohdista jää jäljelle neljännes (dB). Vahvistus muuttuu hitaasti
/// (keskitetty ~30 ms ikkuna kahdesti), joten aaltomuoto ei vääristy.
fn even(x: &mut [f32]) {
    let w = FS as usize * 15 / 1000;
    let smooth = |v: &[f32]| -> Vec<f32> {
        let mut c = vec![0f64; v.len() + 1];
        for (i, y) in v.iter().enumerate() { c[i + 1] = c[i] + *y as f64; }
        (0..v.len()).map(|i| { let (a, b) = (i.saturating_sub(w), (i + w).min(v.len())); ((c[b] - c[a]) / (b - a) as f64) as f32 }).collect()
    };
    let e: Vec<f32> = smooth(&x.iter().map(|y| y * y).collect::<Vec<_>>()).iter().map(|y| y.max(0.).sqrt()).collect();
    let mut o: Vec<f32> = e.iter().copied().filter(|y| *y > 0.01).collect();
    if o.is_empty() { return; }
    o.sort_by(f32::total_cmp);
    let m = o[o.len() / 2];
    let g = smooth(&smooth(&e.iter().map(|y| if *y > m { (m / y).powf(0.75) } else { 1. }).collect::<Vec<_>>()));
    for (y, g) in x.iter_mut().zip(&g) { *y *= g; }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let db: f32 = a.get(3).map_or(0., |s| s.parse().unwrap());
    let (r, vs): (Vec<String>, Vec<Vec<String>>) = (syl(REFR), VERSE.iter().map(|s| syl(s)).collect());
    assert_eq!(r.len(), 21); for v in &vs { assert_eq!(v.len(), 26); }
    let no = [false; 4];
    let s = |v, part, tr, verses, db, pan, cents, ms| Singer { v, part, tr, verses, db, pan, cents, ms };
    let choir = vec![
        s(voice("nainen", 1.00, 0.6), 0, 0., [false, false, true, true], 0., -0.25, 0., 0.),
        s(voice("nainen", 1.05, 0.8), 0, 0., [false, false, false, true], -3., -0.5, 7., 14.),
        s(voice("lapsi", 0.96, 0.8), 0, 0., [false, true, false, true], -3., -0.05, -6., 8.),
        s(voice("nainen", 0.94, 0.7), 1, 0., no, -3., 0.45, 4., 10.),
        s(voice("nainen", 0.97, 0.9), 1, 0., no, -5., 0.6, -7., 18.),
        s(voice("mies", 1.03, 1.0), 2, -12., [true, false, false, true], 0., 0.2, 0., 3.),
        s(voice("mies", 1.08, 1.5), 2, -12., [false, false, false, true], -3., 0.4, 8., 15.),
        s(voice("mies", 0.93, 1.0), 3, -12., no, -1., -0.2, -3., 6.),
        s(voice("mies", 0.89, 1.5), 3, -12., [false, false, false, true], -3., -0.4, 6., 12.),
    ];
    let raw = std::fs::read(&a[1]).unwrap();
    let d = raw.windows(4).position(|w| w == b"data").unwrap() + 8;
    let mut mix: Vec<[f32; 2]> = raw[d..].chunks_exact(4).map(|c| [i16::from_le_bytes([c[0], c[1]]) as f32 / 32768., i16::from_le_bytes([c[2], c[3]]) as f32 / 32768.]).collect();
    let mut dry = vec![[0f32; 2]; mix.len()];
    let solo = |k: usize| choir.iter().filter(|c| c.verses[k]).count() == 1;
    for c in &choir {
        let p = Prosody::NEUTRAL;
        // jokainen säe renderöidään erikseen omalle paikalleen, jotta ajoitus ei pääse liukumaan
        // (alku, taso dB, nuotit): yksinlaulajan säkeistö nousee kuoron tasolle koko säkeen ajaksi
        let mut ph: Vec<(f32, f32, Vec<(&str, f32, f32)>)> = vec![];
        for k in 0..5 {
            let t0 = 8. + k as f32 * 140.;
            for (i0, i1) in [(0, 3), (3, 6), (6, 11), (11, 18), (18, 21)] {
                let at = t0 + DUR[..i0].iter().sum::<f32>();
                ph.push((at, c.db, (i0..i1).map(|i| (r[i].as_str(), PARTS[c.part][i], DUR[i] + if k == 4 && i == 20 { 6. } else { 0. })).collect()));
            }
            if k < 4 && c.verses[k] {
                for (i0, i1) in [(0, 7), (7, 13), (13, 20), (20, 26)] {
                    let at = t0 + 76. + VD[..i0].iter().sum::<f32>();
                    ph.push((at, if solo(k) { 5. } else { c.db }, (i0..i1).map(|i| (vs[k][i].as_str(), VN[i] + c.tr, VD[i])).collect()));
                }
            }
        }
        let mut worst = 0f32;
        for (t0, lvl, q) in &ph {
        let want: f32 = q.iter().map(|n| n.2).sum();
        let mut n: Vec<Note> = q.iter().map(|&(t, h, d)| Note { text: t, pitch: Some(h + c.cents / 100.), beats: d / 2., prosody: p }).collect();
        n.last_mut().unwrap().beats -= TAIL_S / E8 / 2.;
        let mut x = render_song(&n, 200., &c.v, FS);
        even(&mut x);
        worst = worst.max(x.len() as f32 / FS as f32 - 0.25 - want * E8);
        let off = ((c.ms / 1000. - 0.25 + t0 * E8) * FS as f32) as i64;
        let (gl, gr) = (((1. - c.pan) / 2.).sqrt(), ((1. + c.pan) / 2.).sqrt());
        let g = 10f32.powf(lvl / 20.);
        for (i, y) in x.iter().enumerate() {
            let j = i as i64 + off;
            if j < 0 || j as usize >= dry.len() { continue; }
            dry[j as usize][0] += y * g * gl; dry[j as usize][1] += y * g * gr;
        }
        }
        println!("{:7} osa {} pisin ylitys {:.0} ms", c.v.name, c.part, worst * 1000.);
    }
    let (mut vl, mut vr) = (Verb::new(0), Verb::new(23));
    let g = 10f32.powf(db / 20.);
    let mut stem = vec![];
    for (m, x) in mix.iter_mut().zip(&dry) {
        let e = (x[0] + x[1]) * 0.012;
        let (a, b) = (g * (x[0] + vl.run(e) * 1.4), g * (x[1] + vr.run(e) * 1.4));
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
