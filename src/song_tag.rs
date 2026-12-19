//! `[laulu tempo=90] Tuu(C4) tuu(D4) tu(E4)pak(E4) ka(D4)rul(C4) laa(C4:2) [/laulu]`
//!
//! Tavu ja sen nuotti suluissa: sävel (C–H/B, ylennys `#` tai alennus `b`, oktaavi) ja
//! valinnainen kesto iskuina kaksoispisteen jälkeen (oletus 1; myös `0.5` ja `1/2`).
//! `(-)` tai `(-:2)` on tauko. Välilyönti tavun edessä aloittaa uuden sanan.
//! Otsakkeen valinnat: `tempo=` (iskua minuutissa, oletus 100) ja `transpose=` (puolisäveliä).
//! Tunnetagit toimivat laulun sisällä: `[emotion: viha] tip(G4)` … `[/emotion]`.
//! Myös englanniksi `[song ...] ... [/song]`.

/// Tekstin osa: puhetta (tunnetageineen) tai laulua.
#[derive(Debug, PartialEq)]
pub enum Part {
    Speech(String),
    Song { tempo: f32, notes: Vec<SongNote> },
}

/// Tavu, sävel (MIDI, transponoituna; `None` = tauko), kesto iskuina ja voimassa oleva
/// tunne (tagin arvo, esim. `"viha 0.8"`; kutsuja muuttaa sen prosodiaksi äänen mukaan).
#[derive(Debug, PartialEq)]
pub struct SongNote {
    pub text: String,
    pub pitch: Option<f32>,
    pub beats: f32,
    pub emotion: Option<String>,
}

/// Poimii tekstistä tunnetagit (päivittää `emotion`) ja palauttaa tekstin ilman niitä.
fn take_tags(text: &str, emotion: &mut Option<String>, warnings: &mut Vec<String>) -> String {
    let mut out = String::new();
    let mut rest = text;
    while let Some(open) = rest.find('[') {
        out.push_str(&rest[..open]);
        let Some(close) = rest[open..].find(']') else {
            warnings.push(format!("sulkematon tagi laulussa: '{}'", &rest[open..]));
            return out;
        };
        let tag = rest[open + 1..open + close].trim();
        rest = &rest[open + close + 1..];
        match tag.split_once(':') {
            Some((k, v)) if matches!(k.trim(), "emotion" | "tunne") => *emotion = Some(v.trim().to_string()),
            _ if matches!(tag, "/emotion" | "/tunne") => *emotion = None,
            _ => warnings.push(format!("tagi '[{tag}]' ei toimi laulussa")),
        }
    }
    out.push_str(rest);
    out
}

/// Pilkkoo tekstin puheeksi ja lauluksi. Palauttaa osat ja varoitukset.
pub fn split(text: &str) -> (Vec<Part>, Vec<String>) {
    let mut parts = Vec::new();
    let mut warnings = Vec::new();
    let mut rest = text;
    while let Some((open, tag_len)) = find_open(rest) {
        if !rest[..open].trim().is_empty() {
            parts.push(Part::Speech(rest[..open].to_string()));
        }
        let after = &rest[open + tag_len..];
        let Some(hdr_end) = after.find(']') else {
            warnings.push("sulkematon [laulu-tagi".into());
            rest = "";
            break;
        };
        let header = &after[..hdr_end];
        let body_all = &after[hdr_end + 1..];
        let (body, next) = match find_close(body_all) {
            Some((i, len)) => (&body_all[..i], &body_all[i + len..]),
            None => {
                warnings.push("[/laulu] puuttuu: laulu jatkuu tekstin loppuun".into());
                (body_all, "")
            }
        };
        let (tempo, transpose) = parse_header(header, &mut warnings);
        let notes = parse_body(body, transpose, &mut warnings);
        if !notes.is_empty() {
            parts.push(Part::Song { tempo, notes });
        }
        rest = next;
    }
    if !rest.trim().is_empty() {
        parts.push(Part::Speech(rest.to_string()));
    }
    (parts, warnings)
}

fn find_open(s: &str) -> Option<(usize, usize)> {
    ["[laulu", "[song"]
        .iter()
        .filter_map(|t| {
            s.match_indices(t)
                .find(|(i, _)| matches!(s[i + t.len()..].chars().next(), Some(']' | ' ' | '\t')))
                .map(|(i, _)| (i, t.len()))
        })
        .min()
}

fn find_close(s: &str) -> Option<(usize, usize)> {
    ["[/laulu]", "[/song]"].iter().filter_map(|t| s.find(t).map(|i| (i, t.len()))).min()
}

fn parse_header(h: &str, warnings: &mut Vec<String>) -> (f32, f32) {
    let (mut tempo, mut transpose) = (100.0, 0.0);
    for kv in h.split_whitespace() {
        let Some((k, v)) = kv.split_once('=') else {
            warnings.push(format!("laulun valinta '{kv}' ei ole muotoa nimi=arvo"));
            continue;
        };
        let val = v.replace(',', ".").parse::<f32>().ok().filter(|x| x.is_finite());
        match (k, val) {
            ("tempo", Some(x)) if (20.0..=400.0).contains(&x) => tempo = x,
            ("transpose" | "siirto", Some(x)) if x.abs() <= 48.0 => transpose = x,
            _ => warnings.push(format!("tuntematon tai virheellinen laulun valinta '{kv}'")),
        }
    }
    (tempo, transpose)
}

fn parse_body(body: &str, transpose: f32, warnings: &mut Vec<String>) -> Vec<SongNote> {
    let mut notes = Vec::new();
    let mut emotion: Option<String> = None;
    let mut rest = body;
    while let Some(open) = rest.find('(') {
        let Some(close) = rest[open..].find(')') else {
            warnings.push(format!("sulkematon nuotti: '{}'", &rest[open..]));
            return notes;
        };
        let text = take_tags(&rest[..open], &mut emotion, warnings);
        let spec = rest[open + 1..open + close].trim();
        rest = &rest[open + close + 1..];
        let (pitch_s, beats_s) = spec.split_once(':').unwrap_or((spec, "1"));
        let Some(beats) = parse_beats(beats_s.trim()) else {
            warnings.push(format!("virheellinen kesto '{beats_s}' nuotissa '({spec})'"));
            continue;
        };
        let pitch = match pitch_s.trim() {
            "-" => None,
            p => match parse_pitch(p) {
                Some(m) => Some(m + transpose),
                None => {
                    warnings.push(format!("tuntematon sävel '{p}' (esim. C4, F#3, Bb4, -)"));
                    continue;
                }
            },
        };
        if pitch.is_some() && text.trim().is_empty() {
            warnings.push(format!("nuotilta '({spec})' puuttuu tavu"));
            continue;
        }
        notes.push(SongNote { text, pitch, beats, emotion: emotion.clone() });
    }
    if !rest.trim().is_empty() {
        warnings.push(format!("tavu ilman nuottia ohitettiin: '{}'", rest.trim()));
    }
    notes
}

/// Sävelnimi MIDI-numeroksi: `C4` = 60, `A4` = 69; `H` = `B`; ylennys `#`, alennus `b`.
fn parse_pitch(s: &str) -> Option<f32> {
    let mut ch = s.chars();
    let pc = match ch.next()?.to_ascii_uppercase() {
        'C' => 0,
        'D' => 2,
        'E' => 4,
        'F' => 5,
        'G' => 7,
        'A' => 9,
        'B' | 'H' => 11,
        _ => return None,
    };
    let rest = ch.as_str();
    let (acc, oct) = match rest.chars().next()? {
        '#' => (1, &rest[1..]),
        'b' => (-1, &rest[1..]),
        _ => (0, rest),
    };
    let oct: i32 = oct.parse().ok().filter(|o| (-1..=9).contains(o))?;
    Some((12 * (oct + 1) + pc + acc) as f32)
}

fn parse_beats(s: &str) -> Option<f32> {
    let s = s.replace(',', ".");
    let v = match s.split_once('/') {
        Some((a, b)) => a.trim().parse::<f32>().ok()? / b.trim().parse::<f32>().ok()?,
        None => s.parse().ok()?,
    };
    (v.is_finite() && v > 0.0 && v <= 64.0).then_some(v)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pitches() {
        assert_eq!(parse_pitch("C4"), Some(60.0));
        assert_eq!(parse_pitch("A4"), Some(69.0));
        assert_eq!(parse_pitch("F#3"), Some(54.0));
        assert_eq!(parse_pitch("Bb4"), Some(70.0));
        assert_eq!(parse_pitch("h3"), Some(59.0));
        assert_eq!(parse_pitch("X4"), None);
        assert_eq!(parse_pitch("C"), None);
    }

    #[test]
    fn example_song() {
        let (p, w) = split("Kuuntele. [laulu tempo=90] Tuu(C4) tuu(D4) tu(E4)pak(E4) ka(D4)rul(C4) laa(C4:2) (-:1/2)[/laulu] Kiitos.");
        assert!(w.is_empty(), "{w:?}");
        assert_eq!(p.len(), 3);
        assert_eq!(p[0], Part::Speech("Kuuntele. ".into()));
        let Part::Song { tempo, notes } = &p[1] else { panic!() };
        assert_eq!(*tempo, 90.0);
        let texts: Vec<&str> = notes.iter().map(|n| n.text.as_str()).collect();
        assert_eq!(texts, [" Tuu", " tuu", " tu", "pak", " ka", "rul", " laa", " "]);
        assert_eq!(notes[6].beats, 2.0);
        assert_eq!(notes[7], SongNote { text: " ".into(), pitch: None, beats: 0.5, emotion: None });
        assert_eq!(p[2], Part::Speech(" Kiitos.".into()));
    }

    #[test]
    fn transpose_and_warnings() {
        let (p, w) = split("[song transpose=-12 foo=1]la(A4) (Q2) li(C4:x) jää[/song]");
        assert_eq!(w.len(), 4, "{w:?}");
        let Part::Song { notes, .. } = &p[0] else { panic!() };
        assert_eq!(notes.len(), 1);
        assert_eq!(notes[0].pitch, Some(57.0));
    }

    #[test]
    fn emotion_inside_song() {
        let (p, w) = split("[laulu] la(C4) [emotion: viha 0.8] tip(G4)tap(C4) [/emotion] laa(C4) [foo]li(D4)[/laulu]");
        assert_eq!(w.len(), 1, "{w:?}");
        let Part::Song { notes, .. } = &p[0] else { panic!() };
        let e: Vec<Option<&str>> = notes.iter().map(|n| n.emotion.as_deref()).collect();
        assert_eq!(e, [None, Some("viha 0.8"), Some("viha 0.8"), None, None]);
        assert_eq!(notes[1].text, "  tip");
    }

    #[test]
    fn plain_text_is_speech() {
        let (p, w) = split("Hei [emotion: joy]sinä! [laulaja]");
        assert!(w.is_empty());
        assert_eq!(p, vec![Part::Speech("Hei [emotion: joy]sinä! [laulaja]".into())]);
    }
}
