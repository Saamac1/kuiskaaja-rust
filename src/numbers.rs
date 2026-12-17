//! Luvut sanoiksi.

const ONES: [&str; 10] = [
    "nolla", "yksi", "kaksi", "kolme", "neljä", "viisi", "kuusi", "seitsemän", "kahdeksan",
    "yhdeksän",
];

/// 0..999
fn hundreds(o: &mut String, n: u32) {
    let (h, r) = (n / 100, n % 100);
    if h == 1 {
        o.push_str("sata");
    } else if h > 1 {
        o.push_str(ONES[h as usize]);
        o.push_str("sataa");
    }
    if h != 0 && r != 0 {
        o.push(' ');
    }
    if r >= 20 {
        o.push_str(ONES[(r / 10) as usize]);
        o.push_str("kymmentä");
        if r % 10 != 0 {
            o.push_str(ONES[(r % 10) as usize]);
        }
    } else if r > 10 {
        o.push_str(ONES[(r - 10) as usize]);
        o.push_str("toista");
    } else if r == 10 {
        o.push_str("kymmenen");
    } else if r != 0 {
        o.push_str(ONES[r as usize]);
    }
}

/// 0..999 999 999 suomeksi, osat välilyönnein (sivupainot).
fn number(o: &mut String, n: u32) {
    if n == 0 {
        o.push_str(ONES[0]);
        return;
    }
    let (m, t, r) = (n / 1_000_000, n / 1000 % 1000, n % 1000);
    if m == 1 {
        o.push_str("miljoona");
    } else if m > 1 {
        hundreds(o, m);
        o.push_str(" miljoonaa");
    }
    if m != 0 && (t != 0 || r != 0) {
        o.push(' ');
    }
    if t == 1 {
        o.push_str("tuhat");
    } else if t > 1 {
        hundreds(o, t);
        o.push_str("tuhatta");
    }
    if t != 0 && r != 0 {
        o.push(' ');
    }
    if r != 0 {
        hundreds(o, r);
    }
}

/// Korvaa numerojonot suomenkielisillä sanoilla. Yli 9-numeroisista jonoista
/// luetaan vain 9 ensimmäistä numeroa.
pub fn expand_numbers(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut chars = s.chars().peekable();
    while let Some(c) = chars.next() {
        let Some(d) = c.to_digit(10).filter(|_| c.is_ascii_digit()) else {
            out.push(c);
            continue;
        };
        let (mut v, mut digits) = (d, 1);
        while let Some(d) = chars.peek().filter(|c| c.is_ascii_digit()).and_then(|c| c.to_digit(10)) {
            if digits < 9 {
                v = v * 10 + d;
            }
            digits += 1;
            chars.next();
        }
        number(&mut out, v);
    }
    out
}

#[cfg(test)]
mod tests {
    use super::expand_numbers as e;

    #[test]
    fn small() {
        assert_eq!(e("0"), "nolla");
        assert_eq!(e("7"), "seitsemän");
        assert_eq!(e("10"), "kymmenen");
        assert_eq!(e("11"), "yksitoista");
        assert_eq!(e("20"), "kaksikymmentä");
        assert_eq!(e("42"), "neljäkymmentäkaksi");
    }

    #[test]
    fn large() {
        assert_eq!(e("100"), "sata");
        assert_eq!(e("150"), "sata viisikymmentä");
        assert_eq!(e("1000"), "tuhat");
        assert_eq!(e("2024"), "kaksituhatta kaksikymmentäneljä");
        assert_eq!(e("1000000"), "miljoona");
        assert_eq!(
            e("999999999"),
            "yhdeksänsataa yhdeksänkymmentäyhdeksän miljoonaa \
             yhdeksänsataa yhdeksänkymmentäyhdeksäntuhatta \
             yhdeksänsataa yhdeksänkymmentäyhdeksän"
        );
    }

    #[test]
    fn in_text() {
        assert_eq!(e("Huoneessa 3 luurankoa."), "Huoneessa kolme luurankoa.");
        assert_eq!(e("1234567890"), e("123456789"));
    }
}
