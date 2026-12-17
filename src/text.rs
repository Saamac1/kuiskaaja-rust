//! Teksti -> foneemikoodit -> tokenit, sekä tavu-, sana- ja lausetiedot.

use crate::phonemes::{
    self as ph, is_pause, is_sentence_end, is_vowel, AE, COM, END, EXCL, LAUGH, NG, OE, Q, SIGH, SP,
};

/// Hakasulkeissa annettavat ääntelytapahtumat.
fn event(tag: &str) -> Option<u8> {
    match tag.trim().to_lowercase().as_str() {
        "nauru" | "laugh" => Some(LAUGH),
        "huokaus" | "sigh" => Some(SIGH),
        _ => None,
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Tok {
    pub code: u8,
    pub long: bool,
    /// minkä spanin tekstistä token tuli
    pub span: usize,
}

/// Raakakoodit ja kunkin koodin span.
#[derive(Debug, Default)]
pub struct Raw {
    pub codes: Vec<u8>,
    pub span: Vec<usize>,
}

impl Raw {
    fn push(&mut self, c: u8, span: usize) {
        self.codes.push(c);
        self.span.push(span);
    }

    /// Lisää tekstin raakakoodeiksi. Numerot pitää laajentaa ennen tätä.
    /// Hakasulkeissa oleva teksti ohitetaan (varattu merkinnöille, esim. `[emotion: anger]`),
    /// paitsi ääntelytapahtumat `[nauru]`/`[laugh]` ja `[huokaus]`/`[sigh]`, jotka ovat omia sanojaan.
    pub fn append(&mut self, s: &str, span: usize) {
        let mut tag: Option<String> = None;
        for ch in s.chars() {
            match ch {
                '[' => tag = Some(String::new()),
                ']' if tag.is_some() => {
                    if let Some(e) = event(&tag.take().unwrap_or_default()) {
                        if self.codes.last().is_some_and(|&c| !is_pause(c)) {
                            self.push(SP, span);
                        }
                        self.push(e, span);
                        self.push(SP, span);
                    }
                }
                _ if tag.is_some() => tag.as_mut().unwrap().push(ch),
                'ä' | 'Ä' => self.push(AE, span),
                'ö' | 'Ö' => self.push(OE, span),
                'å' | 'Å' => self.push(b'o', span),
                'ü' | 'Ü' => self.push(b'y', span),
                _ if ch.is_ascii() => match ch.to_ascii_lowercase() as u8 {
                    b'c' | b'q' => self.push(b'k', span),
                    b'w' => self.push(b'v', span),
                    b'x' => {
                        self.push(b'k', span);
                        self.push(b's', span);
                    }
                    b'z' => {
                        self.push(b't', span);
                        self.push(b's', span);
                    }
                    b'.' => self.push(END, span),
                    b'!' => self.push(EXCL, span),
                    b',' | b';' | b':' | b'-' => self.push(COM, span),
                    b'?' => self.push(Q, span),
                    b' ' | b'\t' | b'\n' | b'\r' => {
                        if self.codes.last().is_some_and(|&c| !is_pause(c)) {
                            self.push(SP, span);
                        }
                    }
                    c => {
                        if ph::find(c).is_some() && !is_pause(c) {
                            self.push(c, span);
                        }
                    }
                },
                _ => {}
            }
        }
    }
}

/// ng -> ŋŋ, nk -> ŋk, tuplakirjaimet -> pitkä äänne, päällekkäiset tauot yhdeksi.
pub fn to_toks(raw: &Raw) -> Vec<Tok> {
    let r = &raw.codes;
    let mut t: Vec<Tok> = Vec::with_capacity(r.len());
    let mut i = 0;
    while i < r.len() {
        let mut c = r[i];
        let span = raw.span[i];
        let next = r.get(i + 1).copied();
        if c == b'n' && next == Some(b'g') {
            t.push(Tok { code: NG, long: true, span });
            i += 2;
            continue;
        }
        if c == b'n' && next == Some(b'k') {
            c = NG;
        }
        if !is_pause(c) && next == Some(c) {
            t.push(Tok { code: c, long: true, span });
            i += 2;
            continue;
        }
        // päällekkäiset tauot: pidä pisin (lauseen loppu voittaa tauon ja välin)
        if is_pause(c) {
            if let Some(last) = t.last_mut().filter(|l| is_pause(l.code)) {
                if c != SP && !(c == COM && is_sentence_end(last.code)) {
                    last.code = c;
                }
                i += 1;
                continue;
            }
        }
        t.push(Tok { code: c, long: false, span });
        i += 1;
    }
    t
}

/// Tokenin sana lauseessa, lauseen sanamäärä, tavun numero sanassa, puolipitkä vokaali,
/// fraasin viimeinen tavu ja lause.
#[derive(Debug, Clone, Copy, Default)]
pub struct TokInfo {
    /// sanan numero lauseen sisällä
    pub word: usize,
    /// lauseen sanamäärä (taukojen määrä lauseessa + 1)
    pub sent_words: usize,
    pub syl: usize,
    pub halflong: bool,
    pub phrase_final: bool,
    /// lauseen numero
    pub sentence: usize,
    /// lause päättyy huutomerkkiin
    pub exclaim: bool,
}

pub fn analyse(t: &[Tok]) -> Vec<TokInfo> {
    let nt = t.len();
    let mut info = vec![TokInfo::default(); nt];
    let (mut word, mut syl, mut prev_vowel) = (0usize, None::<usize>, false);
    let mut sentence = 0usize;
    for i in 0..nt {
        let c = t[i].code;
        info[i] = TokInfo { word, syl: syl.unwrap_or(0), sentence, ..Default::default() };
        if is_pause(c) {
            word += 1;
            syl = None;
            prev_vowel = false;
            info[i].word = word;
            if is_sentence_end(c) {
                sentence += 1;
                word = 0;
            }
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

    // lausekohtaiset tiedot: sanamäärä ja huutomerkki
    let mut start = 0;
    while start < nt {
        let s = info[start].sentence;
        let end = (start..nt).find(|&j| info[j].sentence != s).unwrap_or(nt);
        let last = t[end - 1].code;
        // Viimeisen tokenin sananumero = lauseen taukojen määrä (päättävä tauko mukaan lukien),
        // sanamäärä on siitä yksi enemmän, kuten C-versiossa koko tekstille.
        let sent_words = info[end - 1].word + 1;
        for x in &mut info[start..end] {
            x.sent_words = sent_words;
            x.exclaim = last == EXCL;
        }
        start = end;
    }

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
        if c == COM || is_sentence_end(c) {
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
    info
}

#[cfg(test)]
mod tests {
    use super::*;

    fn toks(s: &str) -> Vec<Tok> {
        let mut r = Raw::default();
        r.append(s, 0);
        to_toks(&r)
    }

    fn codes(s: &str) -> String {
        toks(s)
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
        assert_eq!(codes("  Hei , sinä.  "), "hei,sinA.");
        assert_eq!(codes("Mitä?"), "mitA?");
        assert_eq!(codes("Älä!!!"), "AlA!");
        assert_eq!(codes("Ei. , no"), "ei.no");
    }

    #[test]
    fn events_are_words() {
        assert_eq!(codes("ha [nauru]hei[huokaus]"), "ha @ hei ~ ");
        assert_eq!(codes("[Laugh] [SIGH] [nauruu]"), "@ ~ ");
    }

    #[test]
    fn tags_are_not_spoken() {
        assert_eq!(codes("Hei [emotion: anger]sinä"), "hei sinA");
        assert_eq!(codes("a[b]a"), "aa"); // tagi ei ole sanaraja
        assert_eq!(codes("auki [kesken"), "auki ");
        assert_eq!(codes("loppu]"), "loppu");
    }

    #[test]
    fn spans_are_tracked() {
        let mut r = Raw::default();
        r.append("ka ", 0);
        r.append("la", 1);
        let t = to_toks(&r);
        assert_eq!(t.iter().map(|t| t.span).collect::<Vec<_>>(), [0, 0, 0, 1, 1]);
    }

    #[test]
    fn halflong_and_final() {
        // ka-la: kevyt ensitavu -> toisen tavun a puolipitkä; viimeinen a fraasin lopussa
        let info = analyse(&toks("kala"));
        assert_eq!(info[0].sent_words, 1);
        assert!(info[3].halflong);
        assert!(info[3].phrase_final);
        assert!(!info[1].phrase_final);
    }

    #[test]
    fn sentences() {
        // "ei. no on!" -> lause 0: ei. (sanat 2, kuten C:ssä: päättävä tauko kasvattaa laskuria)
        let t = toks("ei. no on!");
        let info = analyse(&t);
        let s: Vec<_> = info.iter().map(|i| (i.sentence, i.word, i.sent_words, i.exclaim)).collect();
        assert_eq!(s[0], (0, 0, 2, false)); // e
        assert_eq!(s[3], (1, 0, 3, true)); // n
        assert_eq!(s[6], (1, 1, 3, true)); // o (on)
    }
}
