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
| `verdi-dies-irae` | Verdi, Messa da Requiem (1874), Dies irae t. 1–91; nuotit haetaan rakennettaessa: [tuomas2/verdi-requiem](https://github.com/tuomas2/verdi-requiem) (CPDL:n editio); lopetus (paluu t. 11–19) oma |
| `greensleeves` | perinteinen, 1500-luku; oma sovitus (vain soittimet) |
| `vihreahiha` | Greensleeves laulettuna; suomennos ja keskiaikatyylinen sovitus omia |
| `vuodenajat` | Vivaldi, op. 8 nro 1–4 (1725), kaikki 12 osaa; nuotit haetaan rakennettaessa Mutopiasta ([VivaldiA/O8](https://github.com/MutopiaProject/MutopiaProject/tree/master/ftp/VivaldiA/O8), J. Williams, CC BY-SA 4.0), joten myös äänitteet ovat CC BY-SA. Kuoro laulaa partituurin sonetit; laulurytmit, kuorosoinnutus, soitinnus ja lyömäsoittimet omia |
| `totentanz` | Liszt, Totentanz S.126 (1865), koko teos; nuotit PhilTA:n [MuseScore-partituurista](https://musescore.com/user/2749876/scores/3169401), jonka joutuu lataamaan itse, siksi rakennetaan erikseen: `totentanz/tee.sh MIDISIDIOUS-KANSIO TOTENTANZ.mxl`. Lisäsana `chiptune` tekee rinnakkaisversion chiptune-pankille: 50 Hz:n ruututila, arpeggiosoinnut, oma rumpukomppi, ei kaikua, tempo 1,25-kertainen (muu nopeus: `chiptune 1.4`). Kuoron osuudet (Dies irae -sekvenssi), soitinnus ja loppunousun glissandot omia |
| `myrsky` | Beethoven, pianosonaatti op. 31 nro 2 "Myrsky" (1802), kaikki osat ilman kertauksia; `myrsky/tee.sh MIDISIDIOUS-KANSIO` hakee nuotit [craigsapp/beethoven-piano-sonatas](https://github.com/craigsapp/beethoven-piano-sonatas) -kokoelmasta (Craig Stuart Sapp). Orkestrointi, kuoro ja sanat omia; sanat mukailevat Arielin laulua (Shakespeare, Myrsky I.2) |
| `toccata` | Bach, Toccata ja fuuga d-molli BWV 565; `toccata/tee.sh MIDISIDIOUS-KANSIO` hakee nuotit Mutopiasta (CC0). Fuugassa kuoro laulaa Kyrien teeman piilevään melodiaan. Orkestrointi, voimakkuudet, rummut ja kuoro-osuudet omia |
| `kimalainen` | Rimski-Korsakov, Kimalaisen lento oopperasta Tsaari Saltan (1900); `kimalainen/tee.sh MIDISIDIOUS-KANSIO` hakee nuotit (nokkahuilu ja piano) [abc_search-kokoelmasta](https://github.com/baobach/abc_search), jossa ei ole lisenssimerkintää. Vain soittimet, ei laulua. Kimalainen lentää panoroinnilla. Lisäsana `chiptune` tekee rinnakkaisversion chiptune-pankille: ei kaikua, 50 Hz:n ruututila, arpeggiosoinnut ja laukkakomppi, kuudestoistaosa tasan 4 ruutua (muu nopeus: `chiptune 3`). Lisäsana `tekno` tekee samasta pankista teknoversion: 150 iskua minuutissa, tasabasari, pumppaava pulssibasso urkupisteenä, happolinja, kimalainen liukuvana dronena (nopea kuvio jää taustalle), oma intro, tahdit 39–90 kahdesti ja ennen kumpaakin pudotusta oma trance-nostatus (supersaha, portti, näppäily, kohinanousu); kaikua lähinnä suvannoissa. Orkestrointi ja lyömäsoittimet omia |
| `uusimaailma` | Dvořák, sinfonia nro 9 e-molli op. 95 "Uudesta maailmasta" (1893), kaikki neljä osaa (vain soittimet, kuten alkuperäisessä); `uusimaailma/tee.sh MIDISIDIOUS-KANSIO` hakee partituurin Mutopiasta (Keith OHara, CC BY-SA 4.0), joten myös äänite on CC BY-SA. Sävelet partituurista, trumpettien oktaavi korjattu; soitinnus, osa tempoista ja sotarumpu omia. 1. osan esittelyjakson ja scherzon alun kertaukset jätetty pois |
| `nocturnes` | Debussy, Nocturnes (1899): Nuages, Fêtes ja Sirènes kokonaan; rakennetaan erikseen: `nocturnes/tee.sh MIDISIDIOUS-KANSIO`. Kuoro (8 sopraanoa, 8 mezzoa, sanaton) vain Sirènesissä, kuten alkuperäisessä. Sävelet luettu koneellisesti partituurista (Edition Peters, E.P. 12908; skannaus ei ole repossa) ja korjattu käsin, joten yksittäisiä lukuvirheitä voi olla jäljellä; soitinnus, tempot, voimistumiset ja hiljennykset omia |
| `vaeltajan-tie` | oma sävellys (vain soittimet) |

`dies-irae/lue.py` lukee LilyPond-partituurin lauluäänet sanoineen. `sovitus.py` muuttaa latinan suomalaisittain
äännetyksi ja kirjoittaa kuorotiedoston, jonka muoto on kuvattu tiedostossa `examples/luurankokuoro.rs`.
