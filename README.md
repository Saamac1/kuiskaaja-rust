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
```

Valinnat: `-v ääni`, `-n luonnollisuus` (0..1, ohittaa äänen oletuksen), `-w tiedosto.wav`,
`-r näytetaajuus` (8000..192000, oletus 16000), `-l` äänilista.

## API

```rust
let v = kuiskaaja::Voice::by_name("kuiskaava_luuranko").unwrap();
let s16: Vec<i16> = kuiskaaja::say("Kuka siellä?", &v, 16000);
let f32s: Vec<f32> = kuiskaaja::render("Kuka siellä?", &v, 48000);
```

Kaikki äänet normalisoidaan samaan äänekkyyteen, −18 LUFS (ITU-R BS.1770,
`TARGET_LUFS`), joten kuiskaus kuuluu yhtä kovaa kuin soinnillinen ääni. Harvat
ylisuuret huiput rajoitetaan pehmeästi enintään 0,98:aan (`LIMIT_CEILING`).
`loudness_lufs()` ja `normalize()` ovat myös julkisia, esim. moottorin mikseriä varten.
Tasot näkee komennolla `cargo run --release --example levels ["teksti"]`.

Omia ääniä: kopioi esiasetus (`Voice` on `Copy`) ja muuta kenttiä.

## Rakenne

| Tiedosto | Sisältö |
|---|---|
| `src/voice.rs` | äänet (`VOICES`) |
| `src/phonemes.rs` | foneemitaulukko (formantit, voimakkuudet, kestot) |
| `src/numbers.rs` | luvut sanoiksi |
| `src/text.rs` | teksti → tokenit, tavut, puolipitkä vokaali, fraasin loppu |
| `src/segs.rs` | segmentit, kestot, painotus, koartikulaatio (`class_tau`, `class_coart`) |
| `src/dsp.rs` | resonaattori, kaistanpäästö, kohina, Rosenberg-pulssi |
| `src/synth.rs` | näytteittäinen synteesi |
| `src/loudness.rs` | äänekkyysmittari (LUFS), tasonormalisointi, pehmeä rajoitin |
| `src/wav.rs` | WAV-kirjoitus |
| `src/main.rs` | `puhu`-komento |

Synteesi on porttaushetkellä bitilleen sama kuin C-versiossa (`-ffp-contract=off`);
tasonormalisointi on Rust-version lisäys. Yhteensopivuutta C:n kanssa ei vaadita.
