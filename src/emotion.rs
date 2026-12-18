//! Kokeellinen tunnetaulukko ja tagien jäsennys `puhu`-komentoa varten.
//!
//! Tämä on ylemmän tason esimerkki, ei osa kirjastoa: varsinainen tunnekirjasto tulee
//! myöhemmin moottorin puolelle. Kirjasto saa vain spanit ja niiden prosodian.
//!
//! Tagit: `[emotion: anger]`, `[emotion: anger 0.6]` (voimakkuus 0..1), `[emotion: neutral]`
//! tai `[/emotion]` palauttaa neutraaliin. Suomeksi myös `[tunne: viha]`.
//! Tagi on voimassa seuraavaan tunnetagiin asti.

use kuiskaaja::Prosody;

/// Tunne: nimi, suomenkieliset ja muut nimet, prosodia soinnillisille ja kuiskaaville äänille,
/// tunteelle tyypillinen rytmi ja äänen laatu (`style`) sekä ääntelyt repliikin alussa ja lopussa.
pub struct Emotion {
    pub name: &'static str,
    pub aliases: &'static [&'static str],
    /// mitattu ja säädetty (examples/tune.rs)
    pub voiced: Prosody,
    pub whisper: Prosody,
    /// käsin asetettu, sama kaikille äänille
    pub style: Style,
    /// lisätään tunteen tekstin alkuun ja loppuun, kun voimakkuus on vähintään [`EVENT_MIN`]
    pub before: &'static str,
    pub after: &'static str,
}

/// Rytmi- ja äänenlaatusäätimet (ks. [`Prosody`]).
#[derive(Clone, Copy)]
pub struct Style {
    pub staccato: f32,
    pub hesitate: f32,
    pub drag: f32,
    pub bounce: f32,
    pub smile: f32,
    pub laugh: f32,
}

const NO_STYLE: Style = Style { staccato: 0.0, hesitate: 0.0, drag: 0.0, bounce: 0.0, smile: 0.0, laugh: 0.0 };

/// Ääntelyt (nauru, huokaus) jätetään pois heikosta tunteesta.
pub const EVENT_MIN: f32 = 0.5;

#[allow(clippy::too_many_arguments)]
const fn p(
    pitch_st: f32, range: f32, rate: f32, gain_db: f32, tension: f32,
    breath: f32, tremolo: f32, jitter: f32, pause_mul: f32, accent: f32,
) -> Prosody {
    Prosody { pitch_st, range, rate, gain_db, tension, breath, tremolo, jitter, pause_mul, accent, ..Prosody::NEUTRAL }
}

/// Tunteiden akustiset piirteet (Murray & Arnott 1993, Banse & Scherer 1996 mukaillen).
/// Arvot on haettu mittaamalla: `cargo run --release --example tune -- tune` (tavoitteet ja
/// kirjallisuuden rajat ovat tiedostossa examples/tune.rs).
/// Kuiskaavissa äänissä perussäveltä ei ole, joten niissä tunne kuuluu tempona,
/// voimakkuutena, jännittyneisyytenä, painoina, taukoina ja vapinana.
#[rustfmt::skip]
pub const EMOTIONS: &[Emotion] = &[
    //            pitch  range rate  gain   tens   breath trem  jit   pause accent
    Emotion { name: "neutral", aliases: &["neutraali"],
        voiced:  Prosody::NEUTRAL,
        whisper: Prosody::NEUTRAL,
        style: NO_STYLE, before: "", after: "" },
    // "Älä. Tule. Lähemmäksi."
    Emotion { name: "anger", aliases: &["viha", "angry", "vihainen"],
        voiced:  p( 3.00, 1.55, 1.17,  5.40,  1.00, 0.05, 0.00, 0.01, 1.00,  0.50),
        whisper: p( 3.00, 1.55, 1.15,  5.12,  1.00, 0.00, 0.00, 0.01, 0.94,  0.20),
        style: Style { staccato: 0.8, ..NO_STYLE }, before: "", after: "" },
    // hätäinen (sanat juoksevat yhteen) ja vapiseva
    Emotion { name: "fear", aliases: &["pelko", "afraid", "peloissaan"],
        voiced:  p( 5.50, 1.40, 1.26,  1.00,  0.03, 0.29, 0.60, 0.06, 1.24,  0.10),
        whisper: p( 5.50, 1.40, 1.26,  1.00,  0.61, 0.15, 0.60, 0.06, 1.45,  0.01),
        style: Style { hesitate: 0.7, ..NO_STYLE }, before: "", after: "" },
    // hidas, venyvä ja joka sanalla matalammalle vajoava: kuulostaa uhkaavalta
    // (syntyi surun yrityksenä; varsinainen suru tehdään myöhemmin)
    Emotion { name: "threat", aliases: &["uhka", "uhkaava", "menacing", "threatening"],
        voiced:  p(-4.00, 0.30, 0.60, -5.00, -1.00, 0.15, 0.10, 0.00, 1.60, -0.40),
        whisper: p(-4.00, 0.30, 0.62, -5.00, -1.00, 0.25, 0.10, 0.00, 1.60, -0.30),
        style: Style { drag: 1.0, ..NO_STYLE }, before: "", after: "" },
    // hymyillen, hyppien ja nauraen (nauru alussa ja lopussa)
    Emotion { name: "joy", aliases: &["ilo", "happy", "iloinen"],
        voiced:  p( 4.00, 1.70, 1.08,  3.00,  0.30, 0.11, 0.00, 0.00, 0.95,  0.30),
        whisper: p( 4.00, 1.70, 1.06,  3.00,  0.55, 0.03, 0.00, 0.00, 0.95,  0.40),
        style: Style { bounce: 0.6, smile: 1.0, laugh: 0.55, ..NO_STYLE }, before: "[nauru] ", after: " [nauru]" },
];

impl Emotion {
    /// Täysi prosodia: mitattu osa ja tyyli.
    pub fn prosody(&self, whisper: bool) -> Prosody {
        let st = self.style;
        Prosody {
            staccato: st.staccato,
            hesitate: st.hesitate,
            drag: st.drag,
            bounce: st.bounce,
            smile: st.smile,
            laugh: st.laugh,
            ..if whisper { self.whisper } else { self.voiced }
        }
    }
}

/// Ääntelytagit, jotka kulkevat tekstin mukana kirjastolle.
fn is_event_tag(tag: &str) -> bool {
    matches!(tag.trim().to_lowercase().as_str(), "nauru" | "laugh" | "huokaus" | "sigh")
}

/// Kuten [`lookup`], mutta palauttaa myös tunteen ääntelyt (alku, loppu) voimakkuuden mukaan.
pub fn resolve(spec: &str, whisper: bool) -> Result<(Prosody, &'static str, &'static str), String> {
    let p = lookup(spec, whisper)?;
    let name = spec.split_whitespace().next().unwrap_or("").to_lowercase();
    let intensity = spec.split_whitespace().nth(1).and_then(|s| s.parse::<f32>().ok()).unwrap_or(1.0);
    let e = EMOTIONS.iter().find(|e| e.name == name || e.aliases.contains(&name.as_str())).expect("lookup löysi");
    Ok(if intensity >= EVENT_MIN { (p, e.before, e.after) } else { (p, "", "") })
}

/// Hakee tunteen nimellä (englanniksi tai suomeksi) ja voimakkuudella, esim. `"viha 0.6"`.
/// `whisper` valitsee kuiskaavien äänten arvot.
pub fn lookup(spec: &str, whisper: bool) -> Result<Prosody, String> {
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
        .find(|e| e.name == name || e.aliases.contains(&name.as_str()))
        .map(|e| e.prosody(whisper).scaled(intensity))
        .ok_or_else(|| format!("tuntematon tunne '{name}'. Vaihtoehdot: {}", names()))
}

pub fn names() -> String {
    EMOTIONS
        .iter()
        .map(|e| format!("{} ({})", e.name, e.aliases.join(", ")))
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
/// ja `[/emotion]`-tagin jälkeen; `whisper` valitsee kuiskaavien äänten arvot.
pub fn parse(text: &str, base: Prosody, whisper: bool) -> Parsed {
    let mut out = Parsed::default();
    let mut cur = base;
    let mut after = "";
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
        if is_event_tag(tag) {
            buf.push_str(&format!("[{tag}]"));
            continue;
        }

        let next = if let Some(name) = tag.strip_prefix('/') {
            match name.trim() {
                "emotion" | "tunne" => Some((base, "", "")),
                other => {
                    out.warnings.push(format!("tuntematon tagi: '[/{other}]'"));
                    None
                }
            }
        } else {
            match tag.split_once(':') {
                Some((key, val)) if matches!(key.trim(), "emotion" | "tunne") => match resolve(val, whisper) {
                    Ok(r) => Some(r),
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
        if let Some((p, before, next_after)) = next {
            if !buf.is_empty() {
                buf.push_str(after);
                out.spans.push((std::mem::take(&mut buf), cur));
            }
            cur = p;
            after = next_after;
            buf.push_str(before);
        }
    }
    buf.push_str(rest);
    if !buf.is_empty() {
        buf.push_str(after);
        out.spans.push((buf, cur));
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn anger() -> Prosody {
        lookup("anger", false).unwrap()
    }

    #[test]
    fn example_sentence() {
        let p = parse(
            "Minä olen tämän luurankoluolan vartija. [emotion: anger]Älä tule lähemmäksi!!!",
            Prosody::NEUTRAL,
            false,
        );
        assert!(p.warnings.is_empty());
        assert_eq!(p.spans.len(), 2);
        assert_eq!(p.spans[0], ("Minä olen tämän luurankoluolan vartija. ".into(), Prosody::NEUTRAL));
        assert_eq!(p.spans[1], ("Älä tule lähemmäksi!!!".into(), anger()));
    }

    #[test]
    fn finnish_intensity_and_reset() {
        let p = parse("[tunne: viha 0.5]a [/tunne]b [emotion: neutral]c", Prosody::NEUTRAL, false);
        assert!(p.warnings.is_empty(), "{:?}", p.warnings);
        assert_eq!(p.spans[0].1, anger().scaled(0.5));
        assert_eq!(p.spans[1].1, Prosody::NEUTRAL);
        assert_eq!(p.spans[2].1, Prosody::NEUTRAL);
    }

    #[test]
    fn bad_tags_warn_and_are_dropped() {
        let p = parse("a [emotion: raivo]b [foo]c [emotion: anger 3]d [kesken", Prosody::NEUTRAL, false);
        assert_eq!(p.warnings.len(), 4, "{:?}", p.warnings);
        assert_eq!(p.spans, vec![("a b c d ".to_string(), Prosody::NEUTRAL)]);
    }

    #[test]
    fn events_are_added_and_passed_through() {
        let p = parse("Hei! [emotion: joy]Jee! [/emotion]Moi [nauru]", Prosody::NEUTRAL, false);
        assert!(p.warnings.is_empty(), "{:?}", p.warnings);
        assert_eq!(p.spans[1].0, "[nauru] Jee!  [nauru]");
        assert_eq!(p.spans[2].0, "Moi [nauru]");
        let p = parse("[emotion: uhka]Voi ei. [emotion: ilo 0.4]Jee", Prosody::NEUTRAL, false);
        assert_eq!(p.spans[0].0, "Voi ei. ");
        assert_eq!(p.spans[1].0, "Jee", "heikko ilo ei naura");
    }

    #[test]
    fn every_emotion_resolves() {
        for e in EMOTIONS {
            for w in [false, true] {
                assert_eq!(lookup(e.name, w).unwrap(), e.prosody(w));
                for a in e.aliases {
                    assert_eq!(lookup(a, w).unwrap(), e.prosody(w));
                }
            }
        }
    }
}
