# kuiskaaja

Pieni suomenkielinen formanttisyntetisaattori (Klatt-tyylinen) Rustilla. Porttaus C-kirjastosta
[`puhe`](../puhe). Kirjastolla ei ole riippuvuuksia eikä se soita ääntä itse: se palauttaa näytteet.

## Käyttö

```sh
cargo build --release
./target/release/puhu "Tervetuloa luolaan."              # soittaa afplaylla (macOS)
./target/release/puhu -v kuiskaava_luuranko "Kuka siellä?"
./target/release/puhu -v luuranko -w luuranko.wav "Kuka siellä?"
./target/release/puhu -l                                  # äänet
./target/release/puhu -v luurankovahti \
  "Minä olen tämän luurankoluolan vartija. [emotion: anger]Älä tule lähemmäksi!!!"
./target/release/puhu -v kertoja -e "suru 0.7" "Luola oli tyhjä."
```

Valinnat: `-v ääni`, `-m laulu.mid`, `-e "tunne [voimakkuus 0..1]"` (koko tekstin tunne), `-n luonnollisuus`
(0..1, ohittaa äänen oletuksen), `-w tiedosto.wav`, `-r näytetaajuus` (8000..192000, oletus 16000),
`-l` äänilista, `--emotions` tunnelista.

## Tunteet

Tekstissä voi olla tunnetageja: `[emotion: anger]`, `[emotion: anger 0.6]` (voimakkuus),
`[emotion: neutral]` tai `[/emotion]` palauttaa neutraaliin. Suomeksi `[tunne: viha]`.
Tagi on voimassa seuraavaan tunnetagiin asti. Tunteet: `neutral`, `anger`/`viha`,
`fear`/`pelko`, `threat`/`uhka`, `joy`/`ilo`.

Tunteilla on oma rytminsä: viha erottelee sanat ("Älä. Tule. Lähemmäksi."), pelko on hätäinen
ja vapiseva (sanat juoksevat yhteen), uhka hidas ja venyvä ja vajoaa joka sanalla matalammalle, ilo hymyilevä
ja hyppivä ja alkaa ja päättyy nauruun. Vihassa monitavuisen sanan alku on korkealla ja
loppu matalalla ("Ä-lä"). Ääntelyt voi kirjoittaa myös itse: `[nauru]`/`[laugh]` ja
`[huokaus]`/`[sigh]`. Alle 0,5:n voimakkuudella tunne ei lisää ääntelyjä.

### Laulu

```sh
puhu -v nainen "[laulu tempo=90] Tuu(C4) tuu(D4) tu(E4)pak(E4) ka(D4)rul(C4) laa(C4:2) [/laulu]"
puhu -v mies "Kuunnelkaa. [laulu tempo=90 transpose=-12] Tuu(C4) tuu(D4) laa(C4:2) (-:1) [/laulu] Kiitos!"
```

Tavun perään suluissa sävel (C–H/B, `#`/`b`, oktaavi; C4 = keski-C) ja valinnainen kesto
iskuina (`:2`, `:0.5`, `:1/2`, oletus 1). `(-)` on tauko. Välilyönti tavun edessä aloittaa uuden
sanan. Otsakkeessa `tempo=` (iskua minuutissa) ja `transpose=` (puolisäveliä, esim. −12 miesäänelle).
Tunnetagit toimivat laulussa: `[emotion: viha] tip(G4) tap(C4) [/emotion]` huutaa.
Vokaalit venyvät nuotin mittaisiksi, konsonantit soivat juuri ennen iskua ja sävel liukuu
nuotista toiseen vokaalin alussa (legato). Pitkissä nuoteissa on vibrato, laulajan formantti
korostaa ~3 kHz:n aluetta ja korkeilla nuoteilla F1 nousee perussävelen yläpuolelle. Kuiskaavat äänet kuiskaavat
laulun rytmissä; sävel kuuluu niissä pienenä formanttisiirtona. Kirjastossa: `kuiskaaja::sing`
ja `render_song` `Note`-listalla.

### Laulu MIDI-tiedostosta

```sh
puhu -m laulu.mid                         # .mid tai .kar, jossa on sanat
puhu -m kuoro.mid -v nainen,lapsi,mies -r 44100 -w kuoro.wav
```

Jokainen raita, jolla on sanat (lyric-tapahtumat), on oma laulajansa. `-v` antaa äänet laulajille
järjestyksessä ja ohittaa tiedoston omat. `.kar`-tiedostossa melodiaksi valitaan raita, jonka
nuotit osuvat tavujen kohdalle. Soittimia `puhu` ei soita.

- **Sanarajat:** tavuviivat (`Di-` `es`) tai välilyönnit (`" di"` `"es"`). Ilman kumpaakaan jokainen tavu on oma sanansa.
- **Venyvä tavu:** nuotti ilman tavua jatkaa edellistä vokaalia, ja loppukonsonantit siirtyvät viimeiselle nuotille.
- **Soinnusta** lauletaan ylin sävel. Jaetut stemmat kirjoitetaan omille raidoilleen.
- **Merkistö:** UTF-8 tai Latin-1. Sanat luetaan suomen ääntämyksellä.
- **Iskuvoima** säätää säkeen voimakkuutta (96 = perustaso). Taivutusta ja ohjaimia ei lueta.
- **Laulajan asetukset** voi kirjoittaa raidan tekstitapahtumaan, josta muut ohjelmat eivät välitä:
  `kuiskaaja: voice=luuranko formant=1.3 breath=0.6 speed=1.6 gain=-2 detune=7 delay=11 pan=-0.4 tension=0.3 even=1`.
  `formant`, `breath` ja `speed` ovat kertoimia (`speed` oletuksena 1.3), `gain` desibelejä, `detune` senttejä ja
  `delay` millisekunteja. `pan` (-1..1) on stereomiksaajaa varten, sillä `puhu` tekee monon. `tension` lisää kireyttä.
  `even=1` tuo säkeen tavut samalle tasolle ja pehmentää s:t; kuorossa (monta laulajaa) se on oletus, ja `even=0`
  poistaa sen. Suomeksi `ääni`, `väylä`, `henkäys`, `nopeus`, `taso`, `vire`, `viive`, `paikka`, `kireys` ja `tasaa`.
- **Kuoro soi puhtaimmin**, kun vain stemman ensimmäinen laulaja ääntää konsonantit, muut laulavat pelkät vokaalit ja
  tulevat 30–60 ms perässä (`delay`). Yhtäaikaiset s:t ja t:t kuulostavat muuten napsahduksilta.

Kirjastossa: `MidiSong::parse(&data)` ja `render`, tai laulajat erikseen `Singer::render`-kutsulla
(näyte 0 on tiedoston alku, joten säestyksen voi laskea päälle).
`phrase_starts` ja `render_phrase` laulavat säe kerrallaan, joten laulun voi laskea soiton aikana.

Tunnetaulukko (`src/emotion.rs`) on kokeellinen ja kuuluu `puhu`-komentoon, ei kirjastoon:
kirjasto ei tiedä tunteista mitään. Varsinainen tunnekirjasto tulee ylemmälle tasolle
(moottoriin), joka kääntää tunteen kirjaston prosodiasäätimiksi (`Prosody`).

Kuiskaavissa äänissä ei ole perussäveltä, joten niissä tunne kuuluu tempona, voimakkuutena,
jännittyneisyytenä (kirkkaus, purkausten terävyys), painoina, taukoina ja vapinana;
sävelsiirto näkyy pienenä formanttisiirtona. Huutomerkki korostaa lauseen painotavuja.
Mitat: `cargo run --release --example emotions`.

Tunnetaulukon arvot on haettu mittaamalla (`examples/tune.rs`): työkalu mittaa puhenopeuden,
taukojen, äänekkyyden, spektrin kallistuksen (alpha ratio), dynamiikan ja perussävelen
muutokset neutraaliin ja hakee prosodia-arvot kohti kirjallisuuden suuntia (erikseen
soinnillisille ja kuiskaaville äänille). Tavoitteet ja kirjallisuuden rajat ovat tiedostossa.

```sh
cargo run --release --example tune -- analyze neutraali.wav vihainen.wav  # piirteet ja erot
cargo run --release --example tune -- sweep tension -1 0 1                # säätimen vaikutus
cargo run --release --example tune -- report                              # taulukko vs tavoitteet
cargo run --release --example tune -- tune                                # hae uudet arvot
```

## API

```rust
let v = kuiskaaja::Voice::by_name("kuiskaava_luuranko").unwrap();
let s16: Vec<i16> = kuiskaaja::say("Kuka siellä?", &v, 16000);
let f32s: Vec<f32> = kuiskaaja::render("Kuka siellä?", &v, 48000);

// prosodia tekstin osille (ylempi taso päättää arvot)
use kuiskaaja::{Prosody, Span};
let tense = Prosody { rate: 1.15, gain_db: 4.0, tension: 0.8, accent: 0.8, ..Prosody::NEUTRAL };
let x = kuiskaaja::render_spans(
    &[Span::neutral("Minä olen vartija. "), Span::new("Älä tule lähemmäksi!", tense)], &v, 16000);
```

`Prosody`-säätimet ovat suhteellisia äänen omiin arvoihin: `pitch_st` (puolisävelet), `range`,
`rate`, `gain_db`, `tension` (−1 veltto .. +1 jännittynyt), `breath`, `tremolo`, `jitter`,
`pause_mul`, `accent` (painotavujen korostus) sekä rytmi ja äänenlaatu: `staccato` (sanat
erillään), `hesitate` (hätäinen), `drag` (venyvä), `bounce` (hyppivä), `smile` (hymyääni) ja
`laugh` (naurava puhe). Spanista toiseen siirrytään pehmeästi (~60 ms). Äänikohtaiset
`Voice::tension_up`/`tension_down` tasaavat jännittyneisyyden vaikutuksen äänten välillä
(`cargo run --release --example tune -- calibrate`).
Hakasulkeissa oleva teksti ohitetaan aina, joten tagit eivät koskaan päädy puheeksi, paitsi
ääntelyt `[nauru]`/`[laugh]` ja `[huokaus]`/`[sigh]`.

Kaikki äänet normalisoidaan samaan äänekkyyteen, −20 LUFS (ITU-R BS.1770,
`TARGET_LUFS`), joten kuiskaus kuuluu yhtä kovaa kuin soinnillinen ääni. `gain_db`
lisätään normalisoinnin jälkeen, joten vihainen repliikki on oikeasti kovempi; taso jättää
sille tilaa. Huiput rajoitetaan −1 dBFS:ään (`LIMIT_CEILING`) huippurajoittimella, joka laskee
vahvistusta pehmeästi (etukatselu 3 ms, palautuminen 80 ms) eikä vääristä aaltomuotoa.
Rajoittimen vaikutus: `cargo run --release --example headroom`.
`loudness_lufs()` ja `normalize()` ovat myös julkisia, esim. moottorin mikseriä varten.
Tasot näkee komennolla `cargo run --release --example levels ["teksti"]`.

Omia ääniä: kopioi esiasetus (`Voice` on `Copy`) ja muuta kenttiä.

## Rakenne

| Tiedosto | Sisältö |
|---|---|
| `src/voice.rs` | äänet (`VOICES`) |
| `src/prosody.rs` | prosodiasäätimet (`Prosody`, `Span`) |
| `src/phonemes.rs` | foneemitaulukko (formantit, voimakkuudet, kestot) |
| `src/numbers.rs` | luvut sanoiksi |
| `src/text.rs` | teksti → tokenit, tavut, puolipitkä vokaali, fraasin loppu |
| `src/segs.rs` | segmentit, kestot, painotus, koartikulaatio (`class_tau`, `class_coart`) |
| `src/dsp.rs` | resonaattori, kaistanpäästö, kohina, Rosenberg-pulssi |
| `src/synth.rs` | näytteittäinen synteesi |
| `src/loudness.rs` | äänekkyysmittari (LUFS), tasonormalisointi, pehmeä rajoitin |
| `src/wav.rs` | WAV-kirjoitus |
| `src/main.rs` | `puhu`-komento |
| `src/song.rs` | laulu: nuotit tavuille, vokaalien venytys, ajoitus |
| `src/midi.rs` | laulu MIDI- ja `.kar`-tiedostosta: sanat, sanarajat, laulajat |
| `examples/choir.rs` | kuoro: `[laulu]`-stemmat usealla äänellä yhteen miksattuna |
| `src/song_tag.rs` | `[laulu]`-tagin jäsennys (`puhu`-komennon osa) |
| `src/emotion.rs` | kokeellinen tunnetaulukko ja tagien jäsennys (`puhu`-komennon osa) |

Synteesi perustuu C-versioon, mutta ei ole enää bitilleen sama: puheen k, p ja t laukeavat terävämmin
(`SHARP_K`, `SHARP_P` ja `SHARP_T` tiedostossa `src/segs.rs`). Isku alkaa täydellä voimalla, k soi seuraavan
vokaalin mukaan ja ennen vokaalia ja sanan lopussa kuuluu lyhyt henkäys. Laulussa purkaus on pehmeä
kuten ennen. Kuiskauksessa t ja p aukeavat henkäyksenä ilman iskua, sanan lopun t sulaa edeltävän vokaalin
väriseen henkäykseen ja l:llä on oma sointi ja nopea siirtymä vokaalista (`WHISPER_*` tiedostossa `src/segs.rs`). Muut Rust-version lisäykset: tasonormalisointi, prosodia ja tunteet,
lausekohtainen intonaatio (C:ssä koko tekstillä oli yksi sävelkaari) ja huutomerkin korostus.
Yhteensopivuutta C:n kanssa ei vaadita.
