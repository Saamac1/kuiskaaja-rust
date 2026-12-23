#!/bin/sh
# Renderöi sovitukset: ./sovitukset/tee.sh MIDISIDIOUS-KANSIO [teos ...]   (tulokset: target/sovitukset)
# Tarvitaan python3, C-kääntäjä ja cargo; dies-irae myös: pip install lilypond mido
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); shift
R=$(cd "$(dirname "$0")/.." && pwd); O=$R/target/sovitukset; mkdir -p "$O"
soita() { (cd "$M" && python3 tools/render.py "$O/$1.mid" -o "$O/$2" --bank fantasy --reverb "$3" --room "$4" --level "$5"); }
kuoro() { (cd "$R" && cargo run -q --release --example luurankokuoro -- "$O/$1.txt" "$O/$1-soittimet.wav" "$O/$1.wav" "$2"); }
for t in ${*:-gaudete o-fortuna dies-irae paholaisen-trilli greensleeves vaeltajan-tie}; do
  T=$(mktemp -d)
  case $t in
  gaudete) cd "$T"; python3 "$R/sovitukset/gaudete/gaudete.py"; cp gaudete.mid "$O/"; soita gaudete gaudete-soittimet.wav .4 .85 .2
    cd "$R"; NOPEUS=1.4 cargo run -q --release --example gaudete -- "$O/gaudete-soittimet.wav" "$O/gaudete.wav" -7;;
  o-fortuna) cd "$T"; python3 "$R/sovitukset/o-fortuna/teos.py"; cp luut.mid "$O/o-fortuna.mid"; cp kuoro.txt "$O/o-fortuna.txt"
    soita o-fortuna o-fortuna-soittimet.wav .4 .9 .2; kuoro o-fortuna -8;;
  dies-irae) cp -r "$R/sovitukset/dies-irae/." "$T"; cd "$T/partituuri"; $(python3 -c 'import lilypond; print(lilypond.executable())') -s score.ly
    cd "$T"; python3 sovitus.py; cp dies.mid "$O/dies-irae.mid"; cp kuoro.txt "$O/dies-irae.txt"
    soita dies-irae dies-irae-soittimet.wav .32 .85 .17; kuoro dies-irae -8;;
  paholaisen-trilli) cd "$T"; python3 "$R/sovitukset/$t/trilli.py"; cp $t.mid "$O/"; cp kuoro.txt "$O/$t.txt"
    soita $t $t-soittimet.wav .35 .8 .2; kuoro $t -17;;
  *) cd "$T"; python3 "$R/sovitukset/soittimet/$t.py"; cp "$t.mid" "$O/"; soita "$t" "$t.wav" .28 .7 .28;;
  esac
  rm -rf "$T"
done
