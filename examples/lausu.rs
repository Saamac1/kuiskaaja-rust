// Lausuu rivit kuiskaten (1) tai matalalla puheäänellä (0); sävel seuraa sanaa puolisävelinä (sovitukset/sentraali).
// cargo run --release --example lausu -- rivit.txt ulos/  : rivi = nimi|nopeus|kuiskaus(0/1)|teksti@sävel teksti@sävel…  -> ulos/nimi.f32 (44100, mono)
use kuiskaaja::{Prosody, Span, Voice};
use std::io::Write;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    for l in std::fs::read_to_string(&a[1]).unwrap().lines() {
        let f: Vec<&str> = l.splitn(4, '|').collect();
        let rate: f32 = f[1].parse().unwrap();
        let wh = f[2] == "1";
        let mut v = Voice::by_name(if wh { "kuiskaus_selkea" } else { "mies" }).unwrap();
        v.speed = 0.85; v.natural = 1.0;
        if wh { v.fscale = 0.96; } else { v.f0 = 84.0; v.fscale = 0.92; v.breath = 0.28; v.tilt = 0.5; v.jitter = 0.014; v.range = 0.55; v.oq = 0.66; }
        let parts: Vec<(String, f32)> = f[3].split('~').map(|w| { let (t, p) = w.rsplit_once('@').unwrap(); (t.to_string(), p.parse().unwrap()) }).collect();
        let sp: Vec<Span> = parts.iter().map(|(t, p)| Span::new(t, Prosody { rate, pitch_st: *p, drag: 0.25, tension: if wh { 0.1 } else { -0.15 }, ..Prosody::NEUTRAL })).collect();
        let x = kuiskaaja::render_spans(&sp, &v, 44100);
        let mut o = std::fs::File::create(format!("{}/{}.f32", a[2], f[0])).unwrap();
        o.write_all(&x.iter().flat_map(|s| s.to_le_bytes()).collect::<Vec<u8>>()).unwrap();
    }
}
