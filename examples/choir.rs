//! Kuoro: sama `[laulu]`-tagi usealla äänellä yhteen miksattuna.
//!
//! cargo run --release --example choir -- laulu.txt kuoro.wav [ääni:siirto[:stemma[:dB]] ...]
//!
//! Tiedoston jokainen `[laulu]`-tagi on oma stemmansa (1 = ensimmäinen, yleensä melodia).
//! `siirto` on puolisäveliä (esim. `mies:-12`), `dB` äänen voimakkuus (oletus 0; jokainen
//! ääni normalisoidaan ensin samaan äänekkyyteen). Ilman ääniä laulavat kaikki soinnilliset
//! äänet: yhdellä stemmalla melodiaa sopivista oktaaveista, kahdella naiset ja lapset
//! sekä mies oktaavia alempaa melodiaa ja miehet stemmaa 2 (basso). Jokainen ääni saa
//! pienen virityseron ja viiveen, jotta kokonaisuus kuulostaa kuorolta eikä yhdeltä ääneltä.

#[path = "../src/song_tag.rs"]
#[allow(dead_code)]
mod song_tag;
#[path = "../src/emotion.rs"]
#[allow(dead_code)]
mod emotion;

use std::fs::File;
use std::io::BufWriter;

use kuiskaaja::{normalize, render_song, Note, Voice, TARGET_LUFS};

const FS: u32 = 44100;
/// Oletuskuoro: ääni, siirto puolisävelinä ja stemma (0-pohjainen).
const DEFAULT_ONE: &[(&str, f32, usize)] =
    &[("nainen", 0.0, 0), ("lapsi", 0.0, 0), ("mies", -12.0, 0), ("luuranko", -12.0, 0), ("robotti", -12.0, 0)];
const DEFAULT_TWO: &[(&str, f32, usize)] =
    &[("nainen", 0.0, 0), ("lapsi", 0.0, 0), ("mies", -12.0, 0), ("mies", 0.0, 1), ("luuranko", 0.0, 1), ("robotti", 0.0, 1)];
/// Äänikohtainen viritysero (senttejä) ja viive (ms) kierrätetään listasta.
const DETUNE_CENTS: [f32; 6] = [0.0, 7.0, -6.0, 4.0, -8.0, 10.0];
const DELAY_MS: [f32; 6] = [0.0, 12.0, 6.0, 18.0, 9.0, 15.0];

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [song, out, voices @ ..] = args.as_slice() else {
        return Err("käyttö: choir laulu.txt kuoro.wav [ääni:siirto ...]".into());
    };
    let text = std::fs::read_to_string(song).map_err(|e| format!("{song}: {e}"))?;
    let (parts, warnings) = song_tag::split(&text);
    for w in &warnings {
        eprintln!("varoitus: {w}");
    }
    let songs: Vec<(f32, Vec<song_tag::SongNote>)> = parts
        .into_iter()
        .filter_map(|p| match p {
            song_tag::Part::Song { tempo, notes } => Some((tempo, notes)),
            song_tag::Part::Speech(_) => None,
        })
        .collect();
    if songs.is_empty() {
        return Err("tiedostossa ei ole [laulu]-tagia".into());
    }

    let choir: Vec<(String, f32, usize, f32)> = if voices.is_empty() {
        let d = if songs.len() >= 2 { DEFAULT_TWO } else { DEFAULT_ONE };
        d.iter().map(|(v, t, p)| (v.to_string(), *t, *p, 0.0)).collect()
    } else {
        voices
            .iter()
            .map(|s| {
                let mut it = s.split(':');
                let v = it.next().unwrap_or_default().to_string();
                let t: f32 = it.next().unwrap_or("0").parse().map_err(|_| format!("virheellinen siirto '{s}'"))?;
                let p: usize = it.next().unwrap_or("1").parse().map_err(|_| format!("virheellinen stemma '{s}'"))?;
                if p == 0 || p > songs.len() {
                    return Err(format!("stemmaa {p} ei ole ('{s}'), stemmoja {}", songs.len()));
                }
                let db: f32 = it.next().unwrap_or("0").parse().map_err(|_| format!("virheellinen voimakkuus '{s}'"))?;
                Ok((v, t, p - 1, db))
            })
            .collect::<Result<_, String>>()?
    };

    let mut mix: Vec<f32> = Vec::new();
    for (k, (name, transpose, part, db)) in choir.iter().enumerate() {
        let (tempo, notes) = &songs[*part];
        let voice = Voice::by_name(name).ok_or_else(|| format!("tuntematon ääni '{name}'"))?;
        if voice.whisper {
            eprintln!("huom: {name} kuiskaa (ei perussäveltä)");
        }
        let shift = transpose + DETUNE_CENTS[k % DETUNE_CENTS.len()] / 100.0;
        let ns: Vec<Note> = notes
            .iter()
            .map(|n| {
                let prosody = n
                    .emotion
                    .as_deref()
                    .and_then(|spec| emotion::lookup(spec, voice.whisper).ok())
                    .unwrap_or(kuiskaaja::Prosody::NEUTRAL);
                Note { text: &n.text, pitch: n.pitch.map(|p| p + shift), beats: n.beats, prosody }
            })
            .collect();
        let x = render_song(&ns, *tempo, &voice, FS);
        let delay = (DELAY_MS[k % DELAY_MS.len()] / 1000.0 * FS as f32) as usize;
        if mix.len() < x.len() + delay {
            mix.resize(x.len() + delay, 0.0);
        }
        let g = 10f32.powf(db / 20.0);
        for (i, v) in x.iter().enumerate() {
            mix[i + delay] += g * v;
        }
        println!(
            "{name:20} stemma {} siirto {shift:+6.2} puolisäveltä, {db:+5.1} dB, viive {:4.1} ms",
            part + 1,
            delay as f32 * 1000.0 / FS as f32
        );
    }
    normalize(&mut mix, FS, TARGET_LUFS);
    let pcm: Vec<i16> = mix.iter().map(|x| (x * 32767.0) as i16).collect();
    let f = File::create(out).map_err(|e| format!("{out}: {e}"))?;
    kuiskaaja::wav::write(BufWriter::new(f), &pcm, FS).map_err(|e| format!("{out}: {e}"))?;
    println!("{out}: {:.1} s, {} ääntä", pcm.len() as f32 / FS as f32, choir.len());
    Ok(())
}
