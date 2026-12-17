//! puhu [-v ääni] [-e tunne] [-n luonnollisuus] [-w tiedosto.wav] [-r näytetaajuus] [-l] "teksti"
//!
//! Ilman -w:tä puhe soitetaan macOS:n afplay-komennolla väliaikaisen WAV-tiedoston kautta.
//! Tekstissä voi olla tunnetageja, esim. "Olen vartija. [emotion: anger]Älä tule lähemmäksi!"

use std::fs::File;
use std::io::BufWriter;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};

use kuiskaaja::{Prosody, Span, Voice, MAX_SAMPLE_RATE, MIN_SAMPLE_RATE};

mod emotion;

const USAGE: &str = "käyttö: puhu [-v ääni] [-e \"tunne [voimakkuus]\"] [-n luonnollisuus 0..1] [-w tiedosto.wav] [-r näytetaajuus] [-l] \"teksti\"
  tunnetagit tekstissä: [emotion: anger], [emotion: anger 0.6], [/emotion]   (suomeksi [tunne: viha])";

struct Args {
    voice: String,
    wav: Option<PathBuf>,
    rate: u32,
    natural: Option<f32>,
    emotion: Option<String>,
    text: String,
}

fn parse_args() -> Result<Option<Args>, String> {
    let mut a = Args {
        voice: "mies".into(),
        wav: None,
        rate: 16000,
        natural: None,
        emotion: None,
        text: "Tervetuloa luolaan.".into(),
    };
    let mut it = std::env::args().skip(1);
    while let Some(arg) = it.next() {
        let mut val = |flag: &str| it.next().ok_or_else(|| format!("{flag} tarvitsee arvon\n{USAGE}"));
        match arg.as_str() {
            "-v" => a.voice = val("-v")?,
            "-w" => a.wav = Some(val("-w")?.into()),
            "-e" => a.emotion = Some(val("-e")?),
            "-r" => {
                let s = val("-r")?;
                a.rate = s
                    .parse()
                    .ok()
                    .filter(|r| (MIN_SAMPLE_RATE..=MAX_SAMPLE_RATE).contains(r))
                    .ok_or_else(|| {
                        format!("näytetaajuuden pitää olla {MIN_SAMPLE_RATE}..{MAX_SAMPLE_RATE}, oli '{s}'")
                    })?;
            }
            "-n" => {
                let s = val("-n")?;
                let n: f32 = s.parse().map_err(|_| format!("luonnollisuuden pitää olla luku, oli '{s}'"))?;
                a.natural = Some(n.clamp(0.0, 1.0));
            }
            "-l" | "--list" => {
                for name in Voice::names() {
                    println!("{name}");
                }
                return Ok(None);
            }
            "--emotions" => {
                println!("{}", emotion::names());
                return Ok(None);
            }
            "-h" | "--help" => {
                println!("{USAGE}");
                return Ok(None);
            }
            _ => a.text = arg,
        }
    }
    Ok(Some(a))
}

fn write_wav(path: &Path, samples: &[i16], rate: u32) -> Result<(), String> {
    let f = File::create(path).map_err(|e| format!("{}: {e}", path.display()))?;
    kuiskaaja::wav::write(BufWriter::new(f), samples, rate).map_err(|e| format!("{}: {e}", path.display()))
}

fn play(samples: &[i16], rate: u32) -> Result<(), String> {
    let path = std::env::temp_dir().join(format!("puhu-{}.wav", std::process::id()));
    write_wav(&path, samples, rate)?;
    let status = Command::new("afplay").arg(&path).status();
    let _ = std::fs::remove_file(&path);
    match status {
        Ok(s) if s.success() => Ok(()),
        Ok(s) => Err(format!("afplay päättyi virheeseen: {s}")),
        Err(e) => Err(format!("afplayn käynnistys epäonnistui: {e} (käytä -w tiedosto.wav)")),
    }
}

fn run() -> Result<(), String> {
    let Some(a) = parse_args()? else { return Ok(()) };
    let mut voice = Voice::by_name(&a.voice).ok_or_else(|| {
        let names: Vec<_> = Voice::names().collect();
        format!("Tuntematon ääni '{}'. Vaihtoehdot: {}", a.voice, names.join(" "))
    })?;
    if let Some(n) = a.natural {
        voice.natural = n;
    }
    let base = match &a.emotion {
        Some(spec) => emotion::lookup(spec, voice.whisper)?,
        None => Prosody::NEUTRAL,
    };
    let parsed = emotion::parse(&a.text, base, voice.whisper);
    for w in &parsed.warnings {
        eprintln!("varoitus: {w}");
    }
    let spans: Vec<Span> = parsed.spans.iter().map(|(t, p)| Span::new(t, *p)).collect();
    let samples = kuiskaaja::say_spans(&spans, &voice, a.rate);
    match &a.wav {
        Some(path) => write_wav(path, &samples, a.rate),
        None => play(&samples, a.rate),
    }
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("{e}");
            ExitCode::FAILURE
        }
    }
}
