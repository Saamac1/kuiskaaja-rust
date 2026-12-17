//! Teksti -> foneemikoodit -> tokenit, sekä tavu- ja sanatiedot.

use crate::phonemes::{self as ph, is_pause, is_vowel, AE, COM, END, NG, OE, Q, SP};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Tok {
    pub code: u8,
    pub long: bool,
}

/// Muuntaa tekstin raakakoodeiksi. Numerot pitää laajentaa ennen tätä.
pub fn to_raw(s: &str) -> Vec<u8> {
    let mut b: Vec<u8> = Vec::with_capacity(s.len());
    for ch in s.chars() {
        match ch {
            'ä' | 'Ä' => b.push(AE),
            'ö' | 'Ö' => b.push(OE),
            'å' | 'Å' => b.push(b'o'),
            'ü' | 'Ü' => b.push(b'y'),
            _ if ch.is_ascii() => match ch.to_ascii_lowercase() as u8 {
                b'c' | b'q' => b.push(b'k'),
                b'w' => b.push(b'v'),
                b'x' => b.extend_from_slice(b"ks"),
                b'z' => b.extend_from_slice(b"ts"),
                b'.' | b'!' => b.push(END),
                b',' | b';' | b':' | b'-' => b.push(COM),
                b'?' => b.push(Q),
                b' ' | b'\t' | b'\n' | b'\r' => {
                    if b.last().is_some_and(|&c| !is_pause(c)) {
                        b.push(SP);
                    }
                }
                c => {
                    if ph::find(c).is_some() && !is_pause(c) {
                        b.push(c);
                    }
                }
            },
            _ => {}
        }
    }
    b
}

/// ng -> ŋŋ, nk -> ŋk, tuplakirjaimet -> pitkä äänne, päällekkäiset tauot yhdeksi.
pub fn to_toks(raw: &[u8]) -> Vec<Tok> {
    let mut t: Vec<Tok> = Vec::with_capacity(raw.len());
    let mut i = 0;
    while i < raw.len() {
        let mut c = raw[i];
        let next = raw.get(i + 1).copied();
        if c == b'n' && next == Some(b'g') {
            t.push(Tok { code: NG, long: true });
            i += 2;
            continue;
        }
        if c == b'n' && next == Some(b'k') {
            c = NG;
        }
        if !is_pause(c) && next == Some(c) {
            t.push(Tok { code: c, long: true });
            i += 2;
            continue;
        }
        // päällekkäiset tauot: pidä pisin
        if is_pause(c) {
            if let Some(last) = t.last_mut().filter(|l| is_pause(l.code)) {
                if c != SP {
                    last.code = c;
                }
                i += 1;
                continue;
            }
        }
        t.push(Tok { code: c, long: false });
        i += 1;
    }
    t
}

/// Päättyykö lause kysymysmerkkiin (lopun taukoja lukuun ottamatta).
pub fn is_question(t: &[Tok]) -> bool {
    for tok in t.iter().rev() {
        if tok.code == Q {
            return true;
        }
        if !is_pause(tok.code) {
            return false;
        }
    }
    false
}

/// Tokenin sana, tavun numero sanassa, puolipitkä vokaali ja fraasin viimeinen tavu.
#[derive(Debug, Clone, Copy, Default)]
pub struct TokInfo {
    pub word: usize,
    pub syl: usize,
    pub halflong: bool,
    pub phrase_final: bool,
}

/// Palauttaa tokenikohtaiset tiedot ja sanojen määrän.
pub fn analyse(t: &[Tok]) -> (Vec<TokInfo>, usize) {
    let nt = t.len();
    let mut info = vec![TokInfo::default(); nt];
    let (mut word, mut syl, mut prev_vowel) = (0usize, None::<usize>, false);
    for i in 0..nt {
        let c = t[i].code;
        info[i] = TokInfo { word, syl: syl.unwrap_or(0), ..Default::default() };
        if is_pause(c) {
            word += 1;
            syl = None;
            prev_vowel = false;
            info[i].word = word;
            continue;
        }
        if is_vowel(c) {
            if !prev_vowel {
                syl = Some(syl.map_or(0, |s| s + 1));
            }
            info[i].syl = syl.unwrap_or(0);
            prev_vowel = true;
        } else {
            prev_vowel = false;
        }
    }
    let nwords = word + 1;

    // puolipitkä vokaali: kevyen (CV) ensitavun jälkeen toisen tavun lyhyt vokaali pitenee
    for i in 0..nt {
        if !is_vowel(t[i].code) || info[i].syl != 0 || t[i].long {
            continue;
        }
        if i > 0 && is_vowel(t[i - 1].code) {
            continue; // vain ensitavun ensimmäinen vokaali
        }
        if i + 1 < nt && is_vowel(t[i + 1].code) {
            continue; // diftongi -> raskas tavu
        }
        let j = i + 1;
        if j + 1 < nt
            && !is_vowel(t[j].code)
            && !is_pause(t[j].code)
            && !t[j].long
            && is_vowel(t[j + 1].code)
            && !t[j + 1].long
        {
            info[j + 1].halflong = true;
        }
    }

    // fraasin viimeinen tavu
    let mut done = false;
    for i in (0..nt).rev() {
        let c = t[i].code;
        if c == COM || c == END || c == Q {
            done = false;
            continue;
        }
        if c == SP {
            continue;
        }
        if is_vowel(c) && !done {
            info[i].phrase_final = true;
            if i == 0 || !is_vowel(t[i - 1].code) {
                done = true;
            }
        }
    }
    (info, nwords)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn codes(s: &str) -> String {
        to_toks(&to_raw(s))
            .iter()
            .map(|t| {
                let c = t.code as char;
                if t.long { format!("{c}{c}") } else { c.to_string() }
            })
            .collect()
    }

    #[test]
    fn letters_and_length() {
        assert_eq!(codes("Tuuli"), "tuuli");
        assert_eq!(codes("kissa"), "kissa");
        assert_eq!(codes("Ääni öisin"), "AAni Oisin");
    }

    #[test]
    fn velar_nasal() {
        assert_eq!(codes("kenkä"), "keNkA");
        assert_eq!(codes("kengät"), "keNNAt");
    }

    #[test]
    fn foreign_letters() {
        assert_eq!(codes("Zorro wax"), "tsorro vaks");
        assert_eq!(codes("Åke"), "oke");
    }

    #[test]
    fn pauses_merge() {
        assert_eq!(codes("  Hei , sinä!  "), "hei,sinA.");
        assert_eq!(codes("Mitä?"), "mitA?");
        assert!(is_question(&to_toks(&to_raw("Kuka siellä?  "))));
        assert!(!is_question(&to_toks(&to_raw("Kuka? Ei kukaan."))));
    }

    #[test]
    fn halflong_and_final() {
        // ka-la: kevyt ensitavu -> toisen tavun a puolipitkä; viimeinen a fraasin lopussa
        let t = to_toks(&to_raw("kala"));
        let (info, nwords) = analyse(&t);
        assert_eq!(nwords, 1);
        assert!(info[3].halflong);
        assert!(info[3].phrase_final);
        assert!(!info[1].phrase_final);
    }
}
