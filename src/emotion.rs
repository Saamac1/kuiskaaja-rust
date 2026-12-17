//! Kokeellinen tunnetaulukko ja tagien jäsennys `puhu`-komentoa varten.
//!
//! Tämä on ylemmän tason esimerkki, ei osa kirjastoa: varsinainen tunnekirjasto tulee
//! myöhemmin moottorin puolelle. Kirjasto saa vain spanit ja niiden prosodian.
//!
//! Tagit: `[emotion: anger]`, `[emotion: anger 0.6]` (voimakkuus 0..1), `[emotion: neutral]`
//! tai `[/emotion]` palauttaa neutraaliin. Suomeksi myös `[tunne: viha]`.
//! Tagi on voimassa seuraavaan tunnetagiin asti.

use kuiskaaja::Prosody;

/// Tunteiden akustiset piirteet (Murray & Arnott 1993, Scherer 2003 mukaillen).
/// Kuiskaavissa äänissä perussäveltä ei ole, joten niissä tunne kuuluu tempona,
/// voimakkuutena, jännittyneisyytenä, painoina, taukoina ja vapinana.
pub const EMOTIONS: &[(&str, &[&str], Prosody)] = &[
    ("neutral", &["neutraali"], Prosody::NEUTRAL),
    (
        "anger",
        &["viha", "angry", "vihainen"],
        Prosody {
            pitch_st: 3.0,
            range: 1.6,
            rate: 1.15,
            gain_db: 4.0,
            tension: 0.8,
            breath: 0.0,
            tremolo: 0.0,
            jitter: 0.01,
            pause_mul: 0.7,
            accent: 0.8,
        },
    ),
    (
        "fear",
        &["pelko", "afraid", "peloissaan"],
        Prosody {
            pitch_st: 6.0,
            range: 1.4,
            rate: 1.3,
            gain_db: 0.0,
            tension: 0.3,
            breath: 0.15,
            tremolo: 0.35,
            jitter: 0.03,
            pause_mul: 0.8,
            accent: 0.2,
        },
    ),
    (
        "sadness",
        &["suru", "sad", "surullinen"],
        Prosody {
            pitch_st: -3.0,
            range: 0.5,
            rate: 0.8,
            gain_db: -4.0,
            tension: -0.6,
            breath: 0.2,
            tremolo: 0.1,
            jitter: 0.0,
            pause_mul: 1.6,
            accent: -0.5,
        },
    ),
    (
        "joy",
        &["ilo", "happy", "iloinen"],
        Prosody {
            pitch_st: 4.0,
            range: 1.5,
            rate: 1.1,
            gain_db: 2.0,
            tension: 0.2,
            breath: 0.03,
            tremolo: 0.0,
            jitter: 0.0,
            pause_mul: 0.9,
            accent: 0.4,
        },
    ),
];

/// Hakee tunteen nimellä (englanniksi tai suomeksi) ja voimakkuudella, esim. `"viha 0.6"`.
pub fn lookup(spec: &str) -> Result<Prosody, String> {
    let mut parts = spec.split_whitespace();
    let name = parts.next().unwrap_or("").to_lowercase();
    let intensity = match parts.next() {
        None => 1.0,
        Some(s) => s
            .parse::<f32>()
            .ok()
            .filter(|x| (0.0..=1.0).contains(x))
            .ok_or_else(|| format!("tunteen voimakkuuden pitää olla 0..1, oli '{s}'"))?,
    };
    if let Some(extra) = parts.next() {
        return Err(format!("ylimääräinen arvo '{extra}' tunteessa '{spec}'"));
    }
    EMOTIONS
        .iter()
        .find(|(n, aliases, _)| *n == name || aliases.contains(&name.as_str()))
        .map(|(_, _, p)| p.scaled(intensity))
        .ok_or_else(|| format!("tuntematon tunne '{name}'. Vaihtoehdot: {}", names()))
}

pub fn names() -> String {
    EMOTIONS
        .iter()
        .map(|(n, a, _)| format!("{n} ({})", a.join(", ")))
        .collect::<Vec<_>>()
        .join(", ")
}

/// Jäsennetty teksti: spanit ja varoitukset tuntemattomista tageista.
#[derive(Debug, Default)]
pub struct Parsed {
    pub spans: Vec<(String, Prosody)>,
    pub warnings: Vec<String>,
}

/// Pilkkoo tekstin tunnetagien kohdalta. `base` on prosodia ennen ensimmäistä tagia
/// ja `[/emotion]`-tagin jälkeen.
pub fn parse(text: &str, base: Prosody) -> Parsed {
    let mut out = Parsed::default();
    let mut cur = base;
    let mut buf = String::new();
    let mut rest = text;
    while let Some(open) = rest.find('[') {
        buf.push_str(&rest[..open]);
        let Some(close) = rest[open..].find(']') else {
            out.warnings.push(format!("sulkematon tagi: '{}'", &rest[open..]));
            rest = "";
            break;
        };
        let tag = rest[open + 1..open + close].trim();
        rest = &rest[open + close + 1..];

        let next = if let Some(name) = tag.strip_prefix('/') {
            match name.trim() {
                "emotion" | "tunne" => Some(base),
                other => {
                    out.warnings.push(format!("tuntematon tagi: '[/{other}]'"));
                    None
                }
            }
        } else {
            match tag.split_once(':') {
                Some((key, val)) if matches!(key.trim(), "emotion" | "tunne") => match lookup(val) {
                    Ok(p) => Some(p),
                    Err(e) => {
                        out.warnings.push(e);
                        None
                    }
                },
                _ => {
                    out.warnings.push(format!("tuntematon tagi: '[{tag}]'"));
                    None
                }
            }
        };
        if let Some(p) = next {
            if !buf.is_empty() {
                out.spans.push((std::mem::take(&mut buf), cur));
            }
            cur = p;
        }
    }
    buf.push_str(rest);
    if !buf.is_empty() {
        out.spans.push((buf, cur));
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn anger() -> Prosody {
        lookup("anger").unwrap()
    }

    #[test]
    fn example_sentence() {
        let p = parse(
            "Minä olen tämän luurankoluolan vartija. [emotion: anger]Älä tule lähemmäksi!!!",
            Prosody::NEUTRAL,
        );
        assert!(p.warnings.is_empty());
        assert_eq!(p.spans.len(), 2);
        assert_eq!(p.spans[0], ("Minä olen tämän luurankoluolan vartija. ".into(), Prosody::NEUTRAL));
        assert_eq!(p.spans[1], ("Älä tule lähemmäksi!!!".into(), anger()));
    }

    #[test]
    fn finnish_intensity_and_reset() {
        let p = parse("[tunne: viha 0.5]a [/tunne]b [emotion: neutral]c", Prosody::NEUTRAL);
        assert!(p.warnings.is_empty(), "{:?}", p.warnings);
        assert_eq!(p.spans[0].1, anger().scaled(0.5));
        assert_eq!(p.spans[1].1, Prosody::NEUTRAL);
        assert_eq!(p.spans[2].1, Prosody::NEUTRAL);
    }

    #[test]
    fn bad_tags_warn_and_are_dropped() {
        let p = parse("a [emotion: raivo]b [foo]c [emotion: anger 3]d [kesken", Prosody::NEUTRAL);
        assert_eq!(p.warnings.len(), 4, "{:?}", p.warnings);
        assert_eq!(p.spans, vec![("a b c d ".to_string(), Prosody::NEUTRAL)]);
    }

    #[test]
    fn every_emotion_resolves() {
        for (name, aliases, prosody) in EMOTIONS {
            assert_eq!(lookup(name).unwrap(), *prosody);
            for a in *aliases {
                assert_eq!(lookup(a).unwrap(), *prosody);
            }
        }
    }
}
