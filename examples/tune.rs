//! Tunteiden mittauspohjainen säätö.
//!
//! ```text
//! cargo run --release --example tune -- analyze a.wav [b.wav ...]   # piirteet, b.. suhteessa a:han
//! cargo run --release --example tune -- report                      # nykyinen taulukko vs tavoitteet
//! cargo run --release --example tune -- sweep tension -1 0 1         # yhden säätimen vaikutus
//! cargo run --release --example tune -- tune [tunne]                # hae arvot, tulosta taulukko
//! cargo run --release --example tune -- ablate sadness              # säädinten vaikutus yksitellen
//! cargo run --release --example tune -- calibrate                   # äänikohtaiset tension_up/down
//! ```
//!
//! Tavoitteet ovat muutoksia neutraaliin samalla äänellä ja tekstillä. Ne ovat kvalitatiivisen
//! kirjallisuuden (Murray & Arnott 1993, Banse & Scherer 1996, Juslin & Laukka 2003)
//! suunnat muutettuina numeroiksi, eivät mitattuja totuuksia.

#[path = "common/features.rs"]
mod features;
#[path = "../src/emotion.rs"]
#[allow(dead_code)]
mod emotion;

use features::{analyze, analyze_opts, read_wav, Features};
use kuiskaaja::{render_spans, Prosody, Span, Voice};

const FS: u32 = 16000;
/// `tune <tunne>` säätää vain yhden tunteen.
static ONLY: std::sync::OnceLock<Option<String>> = std::sync::OnceLock::new();
const TEXTS: &[&str] = &[
    "Minä olen tämän luurankoluolan vartija. Älä tule lähemmäksi.",
    "Huoneessa on 150 luurankoa, ja kengät hukassa.",
];
// luuranko (natural 0, jitter 0,08) on tarkoituksella epävakaa: sen F0-mittaus ei ole luotettava,
// joten se jätetään säädöstä pois. Se käyttää silti soinnillisten arvoja.
const VOICED: &[&str] = &["mies", "nainen", "lapsi"];
const WHISPER: &[&str] = &[
    "kuiskaus",
    "kuiskaava_luuranko",
    "kuiskaus_selkea",
    "luurankovahti",
    "luurankonoita",
    "vanha_luuranko",
    "pikkuluuranko",
    "luurankojattilainen",
    "kertoja",
];

/// Mitattavat muutokset neutraaliin: artikulaatioaika (puhe ilman taukoja) ja tauot ln-suhteena, äänekkyys/kallistus/dynamiikka
/// desibeleinä, F0 puolisävelinä, F0-vaihteluväli ln-suhteena.
const FEATS: [&str; 7] = ["artik.", "tauot", "LUFS", "alpha", "dynamiikka", "F0", "F0-väli"];
/// Virheen mittakaava: tämän verran poikkeamaa = yksi yksikkö kustannusta.
const SCALE: [f32; 7] = [0.04, 0.12, 0.5, 1.0, 1.0, 0.75, 0.08];

struct Target {
    name: &'static str,
    d: [f32; 7],
    /// Kirjallisuuden mukaiset rajat, jotta haku ei oikaise mittarin kautta
    /// (esim. hengittävyys kirkastaa spektriä, mutta viha ei ole hengittävä).
    bounds: &'static [(&'static str, f32, f32)],
}

#[rustfmt::skip]
const TARGETS: &[Target] = &[
    // Tavoitteet on mitattu korvakuulolta hyväksytyistä tunteista (2026-12-18), jotta haku ei
    // vedä niitä takaisin. NaN = ei tavoitetta: rytmisäätimet muuttavat piirrettä tarkoituksella
    // (vihan staccato tauottaa sanat ja laskee sananloput, pelon hätäisyys kutistaa sanavälit).
    // Surun kirkkaus on poikkeus: soinnillinen suru mittautuu henkäisykohinan takia kirkkaammaksi
    // (+1,3 dB), joten tavoitteeksi jää kirjallisuuden mukainen tummuminen.
    //                       artik. tauot  LUFS  alpha  dynam  F0    F0-väli
    Target { name: "anger",   d: [-0.12, f32::NAN, 5.0, 5.0,  1.5,  4.0,  f32::NAN],
             bounds: &[("breath", 0.0, 0.05), ("tension", 0.3, 1.0), ("accent", 0.2, 1.5)] },
    Target { name: "fear",    d: [-0.22, f32::NAN, 1.0, 3.0,  0.3,  6.0,  0.30],
             bounds: &[("tension", 0.0, 1.0)] },
    Target { name: "sadness", d: [ 0.55,  1.90, -5.0, -3.5, -0.9, -5.0, -1.00],
             bounds: &[("accent", -1.0, 0.0), ("tension", -1.0, 0.0)] },
    Target { name: "joy",     d: [-0.08, -0.10,  3.0,  3.0,  0.5,  5.5,  0.75],
             bounds: &[("accent", 0.0, 1.5)] },
];

fn deltas(n: &Features, e: &Features) -> [Option<f32>; 7] {
    let both = |a: Option<f32>, b: Option<f32>| a.zip(b);
    [
        Some(((e.dur - e.pause) / (n.dur - n.pause)).ln()),
        Some(((e.pause + 0.05) / (n.pause + 0.05)).ln()),
        Some(e.lufs - n.lufs),
        Some(e.alpha - n.alpha),
        Some(e.dynamics - n.dynamics),
        both(n.f0_st, e.f0_st).map(|(a, b)| b - a),
        both(n.f0_range, e.f0_range).map(|(a, b)| (b.max(0.1) / a.max(0.1)).ln()),
    ]
}

struct Case {
    voice: Voice,
    text: &'static str,
    neutral: Features,
}

fn cases(names: &[&str]) -> Vec<Case> {
    let mut out = Vec::new();
    for n in names {
        let voice = Voice::by_name(n).unwrap();
        for text in TEXTS {
            let neutral = analyze(&render_spans(&[Span::neutral(text)], &voice, FS), FS);
            out.push(Case { voice, text, neutral });
        }
    }
    out
}

/// Kaikkien tapausten muutokset (rinnakkain).
fn measure(cases: &[Case], p: &Prosody) -> Vec<[Option<f32>; 7]> {
    measure_opts(cases, p, true)
}

fn measure_opts(cases: &[Case], p: &Prosody, f0: bool) -> Vec<[Option<f32>; 7]> {
    std::thread::scope(|s| {
        let hs: Vec<_> = cases
            .iter()
            .map(|c| {
                s.spawn(move || {
                    let x = render_spans(&[Span::new(c.text, *p)], &c.voice, FS);
                    deltas(&c.neutral, &analyze_opts(&x, FS, f0))
                })
            })
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    })
}

fn cost(ds: &[[Option<f32>; 7]], t: &Target) -> f32 {
    let mut sum = 0.0;
    for d in ds {
        for i in 0..7 {
            if let Some(v) = d[i].filter(|_| !t.d[i].is_nan()) {
                sum += ((v - t.d[i]) / SCALE[i]).powi(2);
            }
        }
    }
    sum / ds.len() as f32
}

/// Keskiarvo ja keskihajonta äänten yli.
fn stats(ds: &[[Option<f32>; 7]], i: usize) -> Option<(f32, f32)> {
    let v: Vec<f32> = ds.iter().filter_map(|d| d[i]).collect();
    if v.is_empty() {
        return None;
    }
    let m = v.iter().sum::<f32>() / v.len() as f32;
    let sd = (v.iter().map(|x| (x - m).powi(2)).sum::<f32>() / v.len() as f32).sqrt();
    Some((m, sd))
}

fn print_row(label: &str, ds: &[[Option<f32>; 7]], t: &Target) {
    print!("  {label:8}");
    for i in 0..7 {
        match stats(ds, i) {
            Some((m, sd)) => print!(" {m:+6.2}±{sd:4.2}"),
            None => print!(" {:>11}", "–"),
        }
    }
    println!("  kustannus {:6.1}", cost(ds, t));
}

fn print_header() {
    print!("  {:8}", "");
    for f in FEATS {
        print!(" {f:>11}");
    }
    println!();
}

fn print_target(t: &Target, whisper: bool) {
    print!("  {:8}", "tavoite");
    for i in 0..7 {
        if (whisper && i >= 5) || t.d[i].is_nan() {
            print!(" {:>11}", "–");
        } else {
            print!(" {:+6.2}     ", t.d[i]);
        }
    }
    println!();
}

/// Säädettävät kentät: (nimi, getter/setter-indeksi, alaraja, yläraja, alkuaskel).
const PARAMS: &[(&str, f32, f32, f32)] = &[
    ("pitch_st", -8.0, 10.0, 1.0),
    ("range", 0.2, 2.5, 0.2),
    ("rate", 0.45, 1.6, 0.08),
    ("gain_db", -10.0, 8.0, 1.0),
    ("tension", -1.0, 1.0, 0.2),
    ("pause_mul", 0.3, 2.5, 0.2),
    ("accent", -1.0, 1.5, 0.2),
    ("breath", 0.0, 0.3, 0.05),
];

fn field<'a>(p: &'a mut Prosody, name: &str) -> &'a mut f32 {
    match name {
        "pitch_st" => &mut p.pitch_st,
        "range" => &mut p.range,
        "rate" => &mut p.rate,
        "gain_db" => &mut p.gain_db,
        "tension" => &mut p.tension,
        "pause_mul" => &mut p.pause_mul,
        "accent" => &mut p.accent,
        "breath" => &mut p.breath,
        "tremolo" => &mut p.tremolo,
        "jitter" => &mut p.jitter,
        "staccato" => &mut p.staccato,
        "hesitate" => &mut p.hesitate,
        "drag" => &mut p.drag,
        "bounce" => &mut p.bounce,
        "smile" => &mut p.smile,
        "laugh" => &mut p.laugh,
        _ => panic!("tuntematon kenttä {name}"),
    }
}

/// Koordinaattihaku: jokaista parametria kokeillaan ±askel, parannus hyväksytään,
/// askeleet puolittuvat, kun mikään ei parane.
fn optimize(cases: &[Case], start: Prosody, t: &Target, params: &[&str]) -> Prosody {
    let mut best = start;
    for &(name, lo, hi) in t.bounds {
        let f = field(&mut best, name);
        *f = f.clamp(lo, hi);
    }
    let mut best_cost = cost(&measure(cases, &best), t);
    let mut steps: Vec<f32> = params.iter().map(|n| PARAMS.iter().find(|p| p.0 == *n).unwrap().3).collect();
    for _round in 0..6 {
        let mut improved = true;
        let mut sweeps = 0;
        while improved && sweeps < 8 {
            improved = false;
            sweeps += 1;
            for (k, name) in params.iter().enumerate() {
                let &(_, mut lo, mut hi, _) = PARAMS.iter().find(|p| p.0 == *name).unwrap();
                if let Some(&(_, blo, bhi)) = t.bounds.iter().find(|b| b.0 == *name) {
                    (lo, hi) = (lo.max(blo), hi.min(bhi));
                }
                for dir in [1.0, -1.0] {
                    let mut c = best;
                    let f = field(&mut c, name);
                    *f = (*f + dir * steps[k]).clamp(lo, hi);
                    let cc = cost(&measure(cases, &c), t);
                    if cc < best_cost - 1e-4 {
                        (best, best_cost) = (c, cc);
                        improved = true;
                        break;
                    }
                }
            }
        }
        for s in &mut steps {
            *s *= 0.5;
        }
    }
    best
}

fn fmt_p(p: &Prosody) -> String {
    format!(
        "p({:5.2}, {:4.2}, {:4.2}, {:5.2}, {:5.2}, {:4.2}, {:4.2}, {:4.2}, {:4.2}, {:5.2})",
        p.pitch_st, p.range, p.rate, p.gain_db, p.tension, p.breath, p.tremolo, p.jitter, p.pause_mul, p.accent
    )
}

fn report_or_tune(tune: bool) {
    let classes = [("soinnilliset", VOICED, false), ("kuiskaavat", WHISPER, true)];
    let built: Vec<_> = classes.iter().map(|(_, names, _)| cases(names)).collect();
    let mut table = Vec::new();
    for t in TARGETS.iter().filter(|t| ONLY.get().and_then(|o| o.as_deref()).is_none_or(|o| o == t.name)) {
        let e = emotion::EMOTIONS.iter().find(|e| e.name == t.name).unwrap();
        println!("\n{}:", t.name);
        let mut out = [Prosody::NEUTRAL; 2];
        let mut voiced_tuned = e.voiced;
        for (ci, (cname, _, whisper)) in classes.iter().enumerate() {
            let cs = &built[ci];
            let start = e.prosody(*whisper);
            println!(" {cname} ({} ääntä × {} tekstiä)", cs.len() / TEXTS.len(), TEXTS.len());
            print_header();
            print_target(t, *whisper);
            let before = measure(cs, &start);
            print_row("nyt", &before, t);
            if tune {
                // kuiskauksessa perussäveltä ei voi mitata: sävelsiirto ja vaihteluväli
                // otetaan soinnillisten tuloksesta (siirto näkyy formantteina)
                let (s0, params): (Prosody, &[&str]) = if *whisper {
                    (Prosody { pitch_st: voiced_tuned.pitch_st, range: voiced_tuned.range, ..start },
                     &["rate", "gain_db", "tension", "pause_mul", "accent"])
                } else {
                    (start, &["pitch_st", "range", "rate", "gain_db", "tension", "pause_mul", "accent", "breath"])
                };
                let tuned = optimize(cs, s0, t, params);
                print_row("säädetty", &measure(cs, &tuned), t);
                if !*whisper {
                    voiced_tuned = tuned;
                }
                out[ci] = tuned;
            }
        }
        table.push((t.name, out));
    }
    if tune {
        println!("\nTaulukko (voiced / whisper):");
        for (name, [v, w]) in table {
            println!("  {name:8} voiced:  {}", fmt_p(&v));
            println!("  {name:8} whisper: {}", fmt_p(&w));
        }
    }
}

/// Äänikohtaiset jännittyneisyyden kertoimet: jokaiselle äänelle haetaan `tension_up`
/// (viha, pelko, ilo) ja `tension_down` (suru), joilla tunteiden kirkkausmuutos (alpha) on sama
/// kuin luokan (soinnilliset/kuiskaavat) keskiarvo kertoimella 1.
fn calibrate() {
    const ALPHA: usize = 3;
    let emotions: Vec<_> = emotion::EMOTIONS.iter().filter(|e| e.name != "neutral").collect();
    let alpha_of = |v: Voice, p: &Prosody| -> f32 {
        let c = cases_for(v, false);
        let ds = measure_opts(&c, p, false);
        ds.iter().filter_map(|d| d[ALPHA]).sum::<f32>() / ds.len() as f32
    };
    let unit = |v: Voice| Voice { tension_up: 1.0, tension_down: 1.0, ..v };
    let mut refs = std::collections::HashMap::new();
    for (names, whisper) in [(VOICED, false), (WHISPER, true)] {
        for e in &emotions {
            let p = e.prosody(whisper);
            let m = names.iter().map(|n| alpha_of(unit(Voice::by_name(n).unwrap()), &p)).sum::<f32>() / names.len() as f32;
            refs.insert((whisper, e.name), m);
        }
    }
    let grid: Vec<f32> = (3..=20).map(|k| k as f32 * 0.1).collect();
    println!("{:20} {:>5} {:>5}   {}", "ääni", "up", "down", emotions.iter().map(|e| format!("{:>16}", e.name)).collect::<String>());
    let mut spread = vec![(Vec::new(), Vec::new()); emotions.len()];
    for v0 in kuiskaaja::VOICES {
        let v = unit(*v0);
        // suunnat ovat riippumattomia: ylös haetaan viha/pelko/ilo, alas suru
        let mut best = (1.0f32, 1.0f32);
        for (dir_up, sel) in [(true, true), (false, false)] {
            let chosen: Vec<_> = emotions.iter().filter(|e| (e.prosody(v.whisper).tension >= 0.0) == sel).collect();
            let err = |s: f32| -> f32 {
                let vv = if dir_up { Voice { tension_up: s, ..v } } else { Voice { tension_down: s, ..v } };
                chosen.iter().map(|e| (alpha_of(vv, &e.prosody(v.whisper)) - refs[&(v.whisper, e.name)]).powi(2)).sum()
            };
            let s = grid.iter().copied().min_by(|a, b| err(*a).total_cmp(&err(*b))).unwrap();
            if dir_up { best.0 = s } else { best.1 = s }
        }
        let tuned = Voice { tension_up: best.0, tension_down: best.1, ..v };
        print!("{:20} {:5.2} {:5.2}  ", v.name, best.0, best.1);
        for (k, e) in emotions.iter().enumerate() {
            let (b, a) = (alpha_of(v, &e.prosody(v.whisper)), alpha_of(tuned, &e.prosody(v.whisper)));
            print!("  {b:+5.1} -> {a:+5.1}");
            if v.name != "robotti" {
                spread[k].0.push(b);
                spread[k].1.push(a);
            }
        }
        println!();
    }
    let sd = |x: &[f32]| {
        let m = x.iter().sum::<f32>() / x.len() as f32;
        (x.iter().map(|v| (v - m).powi(2)).sum::<f32>() / x.len() as f32).sqrt()
    };
    println!("\nkirkkausmuutoksen hajonta äänten välillä (dB, ilman robottia):");
    for (e, (b, a)) in emotions.iter().zip(&spread) {
        println!("  {:8} {:4.2} -> {:4.2}", e.name, sd(b), sd(a));
    }
}

fn cases_for(voice: Voice, f0: bool) -> Vec<Case> {
    TEXTS
        .iter()
        .map(|text| Case { voice, text, neutral: analyze_opts(&render_spans(&[Span::neutral(text)], &voice, FS), FS, f0) })
        .collect()
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        Some("analyze") if args.len() >= 2 => {
            let fs: Vec<_> = args[1..]
                .iter()
                .map(|p| read_wav(p).map(|(x, fs)| (p.clone(), analyze(&x, fs))))
                .collect::<Result<_, _>>()
                .unwrap_or_else(|e| {
                    eprintln!("{e}");
                    std::process::exit(1)
                });
            for (path, f) in &fs {
                println!("{path}\n  {f:.2?}");
            }
            for (path, f) in &fs[1..] {
                print!("{path} vs {}:", fs[0].0);
                for (name, d) in FEATS.iter().zip(deltas(&fs[0].1, f)) {
                    match d {
                        Some(v) => print!(" {name} {v:+.2}"),
                        None => print!(" {name} –"),
                    }
                }
                println!();
            }
        }
        Some("report") => report_or_tune(false),
        Some("calibrate") => calibrate(),
        Some("sweep") if args.len() >= 3 => {
            let classes = [("soinnilliset", cases(VOICED)), ("kuiskaavat", cases(WHISPER))];
            let vals: Vec<f32> = args[2..].iter().map(|v| v.parse().expect("luku")).collect();
            for (cname, cs) in &classes {
                println!("{cname}, {}:", args[1]);
                print_header();
                for v in &vals {
                    let mut p = Prosody::NEUTRAL;
                    *field(&mut p, &args[1]) = *v;
                    let ds = measure(cs, &p);
                    print!("  {v:<8}");
                    for i in 0..7 {
                        match stats(&ds, i) {
                            Some((m, sd)) => print!(" {m:+6.2}±{sd:4.2}"),
                            None => print!(" {:>11}", "–"),
                        }
                    }
                    println!();
                }
            }
        }
        Some("ablate") if args.len() >= 2 => {
            // mikä säädin aiheuttaa minkäkin muutoksen: kukin vuorollaan neutraaliksi
            let e = emotion::EMOTIONS.iter().find(|e| e.name == args[1]).expect("tunne");
            const ALL: [&str; 16] = [
                "pitch_st", "range", "rate", "gain_db", "tension", "breath", "tremolo", "jitter",
                "pause_mul", "accent", "staccato", "hesitate", "drag", "bounce", "smile", "laugh",
            ];
            for (cname, cs, whisper) in [("soinnilliset", cases(VOICED), false), ("kuiskaavat", cases(WHISPER), true)] {
                println!("{cname}, {} (rivi = tämä säädin neutraaliksi):", e.name);
                print_header();
                let full = e.prosody(whisper);
                let mut rows = vec![("kaikki".to_string(), full)];
                for f in ALL {
                    let mut p = full;
                    let mut neutral = Prosody::NEUTRAL;
                    let n = *field(&mut neutral, f);
                    if *field(&mut p, f) != n {
                        *field(&mut p, f) = n;
                        rows.push((format!("-{f}"), p));
                    }
                }
                for (name, p) in rows {
                    let ds = measure(&cs, &p);
                    print!("  {name:<8}");
                    for i in 0..7 {
                        match stats(&ds, i) {
                            Some((m, sd)) => print!(" {m:+6.2}±{sd:4.2}"),
                            None => print!(" {:>11}", "–"),
                        }
                    }
                    println!();
                }
            }
        }
        Some("tune") => {
            ONLY.set(args.get(1).cloned()).unwrap();
            report_or_tune(true)
        }
        _ => eprintln!("käyttö: tune analyze a.wav [b.wav ...] | report | tune"),
    }
}
