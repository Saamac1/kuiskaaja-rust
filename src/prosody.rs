//! Prosodian säätimet tekstin osille. Syntetisaattori ei tiedä tunteista mitään:
//! ylempi taso (esim. tunnekirjasto) kääntää tunteen näiksi arvoiksi.

/// Suhteelliset muutokset äänen omiin arvoihin. [`Prosody::NEUTRAL`] ei muuta mitään.
///
/// Arvot rajataan renderöitäessä järkeviin rajoihin (ks. [`Prosody::clamped`]).
/// Spanista toiseen siirrytään pehmeästi (~60 ms), paitsi kestoissa, jotka vaihtuvat
/// äänteen rajalla.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Prosody {
    /// Perussävelen siirto puolisävelinä (−24..24). Kuiskauksessa perussäveltä ei ole,
    /// joten siirto näkyy pienenä formanttien siirtona, jonka korva kuulee korkeutena.
    pub pitch_st: f32,
    /// Intonaation vaihteluvälin kerroin (0..4), 1 = äänen oma.
    pub range: f32,
    /// Puhenopeuden kerroin (0,25..4), 1 = äänen oma.
    pub rate: f32,
    /// Voimakkuus desibeleinä (−40..20). Lisätään tasonormalisoinnin jälkeen, joten
    /// vihainen repliikki on oikeasti kovempi kuin neutraali.
    pub gain_db: f32,
    /// Äänen jännittyneisyys (−1..1): −1 veltto ja pehmeä, +1 jännittynyt ja terävä
    /// (vähemmän tiltiä, lyhyempi avoin vaihe, kapeammat kaistat, terävämmät purkaukset).
    pub tension: f32,
    /// Hengittävyyden lisäys (−1..1), lisätään äänen omaan arvoon.
    pub breath: f32,
    /// Vapinan lisäys (0..1), lisätään äänen omaan arvoon.
    pub tremolo: f32,
    /// Perussävelen epävakauden lisäys (0..0,2), lisätään äänen omaan arvoon.
    pub jitter: f32,
    /// Taukojen pituuden kerroin (0..4).
    pub pause_mul: f32,
    /// Painotavujen korostus (−1..2): sävelhuippu, kesto ja voimakkuus. Negatiivinen latistaa.
    pub accent: f32,
    /// Sanojen erottelu (0..1): sanojen väliin tauko ja jokainen sana päättyy kuin oma
    /// lausahduksensa (pidentyvä loppuvokaali, laskeva sävel) — "Älä. Tule. Lähemmäksi."
    pub staccato: f32,
    /// Hätäinen rytmi (0..1): sanat juoksevat yhteen ilman välejä ja sanojen tempo vaihtelee
    /// ("älää tule lähemmäksi!"). Pelko.
    pub hesitate: f32,
    /// Venyvä puhe (0..1): sanojen ja fraasien loppuvokaalit pitenevät, sävel laskee niissä ja
    /// portaittain joka sanalla (lauseen alusta), sanavälit pitenevät. Suru.
    pub drag: f32,
    /// Hyppivä rytmi (0..1): painotavut nousevat ja pitenevät, painottomat lyhenevät. Ilo.
    pub bounce: f32,
    /// Hymyääni (0..1): huulten levitys nostaa formantteja. Ilo.
    pub smile: f32,
    /// Naurava puhe (0..1): vokaaleissa sykkivä (~4,5 Hz) henkäisy. Ilo.
    pub laugh: f32,
}

impl Prosody {
    pub const NEUTRAL: Prosody = Prosody {
        pitch_st: 0.0,
        range: 1.0,
        rate: 1.0,
        gain_db: 0.0,
        tension: 0.0,
        breath: 0.0,
        tremolo: 0.0,
        jitter: 0.0,
        pause_mul: 1.0,
        accent: 0.0,
        staccato: 0.0,
        hesitate: 0.0,
        drag: 0.0,
        bounce: 0.0,
        smile: 0.0,
        laugh: 0.0,
    };

    /// Lineaarinen sekoitus: `t = 0` antaa `self`, `t = 1` antaa `other`.
    pub fn lerp(&self, other: &Prosody, t: f32) -> Prosody {
        let l = |a: f32, b: f32| a + (b - a) * t;
        Prosody {
            pitch_st: l(self.pitch_st, other.pitch_st),
            range: l(self.range, other.range),
            rate: l(self.rate, other.rate),
            gain_db: l(self.gain_db, other.gain_db),
            tension: l(self.tension, other.tension),
            breath: l(self.breath, other.breath),
            tremolo: l(self.tremolo, other.tremolo),
            jitter: l(self.jitter, other.jitter),
            pause_mul: l(self.pause_mul, other.pause_mul),
            accent: l(self.accent, other.accent),
            staccato: l(self.staccato, other.staccato),
            hesitate: l(self.hesitate, other.hesitate),
            drag: l(self.drag, other.drag),
            bounce: l(self.bounce, other.bounce),
            smile: l(self.smile, other.smile),
            laugh: l(self.laugh, other.laugh),
        }
    }

    /// Voimakkuus 0..1 neutraalista tähän: `p.scaled(0.5)` on puolivoimainen versio.
    pub fn scaled(&self, intensity: f32) -> Prosody {
        Prosody::NEUTRAL.lerp(self, intensity)
    }

    /// Rajaa kentät dokumentoituihin rajoihin; NaN muuttuu neutraaliksi arvoksi.
    pub fn clamped(&self) -> Prosody {
        let c = |x: f32, lo: f32, hi: f32, neutral: f32| if x.is_nan() { neutral } else { x.clamp(lo, hi) };
        Prosody {
            pitch_st: c(self.pitch_st, -24.0, 24.0, 0.0),
            range: c(self.range, 0.0, 4.0, 1.0),
            rate: c(self.rate, 0.25, 4.0, 1.0),
            gain_db: c(self.gain_db, -40.0, 20.0, 0.0),
            tension: c(self.tension, -1.0, 1.0, 0.0),
            breath: c(self.breath, -1.0, 1.0, 0.0),
            tremolo: c(self.tremolo, 0.0, 1.0, 0.0),
            jitter: c(self.jitter, 0.0, 0.2, 0.0),
            pause_mul: c(self.pause_mul, 0.0, 4.0, 1.0),
            accent: c(self.accent, -1.0, 2.0, 0.0),
            staccato: c(self.staccato, 0.0, 1.0, 0.0),
            hesitate: c(self.hesitate, 0.0, 1.0, 0.0),
            drag: c(self.drag, 0.0, 1.0, 0.0),
            bounce: c(self.bounce, 0.0, 1.0, 0.0),
            smile: c(self.smile, 0.0, 1.0, 0.0),
            laugh: c(self.laugh, 0.0, 1.0, 0.0),
        }
    }
}

impl Default for Prosody {
    fn default() -> Self {
        Prosody::NEUTRAL
    }
}

/// Tekstin osa ja sen prosodia. Peräkkäiset spanit puhutaan yhtenä ilmauksena:
/// sanaraja tulee vain siitä, missä tekstissä on välilyönti.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Span<'a> {
    pub text: &'a str,
    pub prosody: Prosody,
}

impl<'a> Span<'a> {
    pub fn new(text: &'a str, prosody: Prosody) -> Self {
        Span { text, prosody }
    }

    pub fn neutral(text: &'a str) -> Self {
        Span { text, prosody: Prosody::NEUTRAL }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn lerp_and_scale() {
        let a = Prosody { pitch_st: 4.0, rate: 2.0, ..Prosody::NEUTRAL };
        assert_eq!(a.scaled(0.0), Prosody::NEUTRAL);
        assert_eq!(a.scaled(1.0), a);
        let h = a.scaled(0.5);
        assert_eq!((h.pitch_st, h.rate, h.range), (2.0, 1.5, 1.0));
    }

    #[test]
    fn clamp() {
        let p = Prosody { rate: 0.0, tension: 5.0, pitch_st: f32::NAN, ..Prosody::NEUTRAL }.clamped();
        assert_eq!((p.rate, p.tension, p.pitch_st), (0.25, 1.0, 0.0));
        assert_eq!(Prosody::NEUTRAL.clamped(), Prosody::NEUTRAL);
    }
}
