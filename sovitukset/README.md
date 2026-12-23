# Sovitukset luurankokuorolle

Kappaleita, joissa kuiskaaja laulaa ja [midisidious](https://github.com/Saamac1/midisidious) soittaa (`fantasy`-pankki).

```sh
./sovitukset/tee.sh ../midisidious              # kaikki
./sovitukset/tee.sh ../midisidious dies-irae    # yksi; tulokset kansioon target/sovitukset
```

| Teos | Lähde |
|---|---|
| `gaudete` | Piae Cantiones 1582 (Woodwardin laitos 1910); säkeistön sävelmä perinteinen; oma sovitus |
| `o-fortuna` | teksti Codex Buranus, 1200-luku; oma sävellys, ei Orffin |
| `dies-irae` | Mozart, KV 626; Breitkopf 1877, Mutopia 2014/03/24-364 (Martin Norbäck, CC0) |
| `paholaisen-trilli` | Tartini, sonaatti g-molli, finaali; viulustemma luettu käsin vanhasta painoksesta, continuo, kuoro, kadenssi ja lopetus omia |
| `greensleeves` | perinteinen, 1500-luku; oma sovitus (vain soittimet) |
| `vaeltajan-tie` | oma sävellys (vain soittimet) |

`dies-irae/lue.py` lukee LilyPond-partituurin lauluäänet sanoineen. `sovitus.py` muuttaa latinan suomalaisittain
äännetyksi ja kirjoittaa kuorotiedoston, jonka muoto on kuvattu tiedostossa `examples/luurankokuoro.rs`.
