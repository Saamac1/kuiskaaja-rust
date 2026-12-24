#!/bin/sh
# Renderöi sovitukset: ./sovitukset/tee.sh MIDISIDIOUS-KANSIO [teos ...]   (tulokset: target/sovitukset)
# Tarvitaan python3, C-kääntäjä ja cargo; dies-irae myös: pip install lilypond mido; verdi-dies-irae hakee nuotit GitHubista
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); shift
R=$(cd "$(dirname "$0")/.." && pwd); O=$R/target/sovitukset
export PYTHONPATH="$R/sovitukset" PYTHONDONTWRITEBYTECODE=1 CC="$R/sovitukset/cc.sh"
soita() { (cd "$M" && python3 tools/render.py "$O/$1.mid" -o "$O/$2" --bank fantasy --reverb "$3" --room "$4" --level "$5"); }
kuoro() { (unset CC; cd "$R" && cargo run -q --release --example luurankokuoro -- "$O/$1.txt" "$O/$1-soittimet.wav" "$O/$1.wav" "$2" $3); }
for t in ${*:-gaudete o-fortuna dies-irae paholaisen-trilli verdi-dies-irae greensleeves vihreahiha vaeltajan-tie vuodenajat}; do
  T=$O/tyo/$t; mkdir -p "$T"; cd "$T"   # työkansio jää talteen
  case $t in
  gaudete) python3 "$R/sovitukset/gaudete/gaudete.py"; cp gaudete.mid "$O/"; soita gaudete gaudete-soittimet.wav .4 .85 .2
    cd "$R"; NOPEUS=1.4 CC=cc cargo run -q --release --example gaudete -- "$O/gaudete-soittimet.wav" "$O/gaudete.wav" -7;;
  o-fortuna) python3 "$R/sovitukset/o-fortuna/teos.py"; cp luut.mid "$O/o-fortuna.mid"; cp kuoro.txt "$O/o-fortuna.txt"
    soita o-fortuna o-fortuna-soittimet.wav .4 .9 .2; kuoro o-fortuna -8;;
  dies-irae) cp -r "$R/sovitukset/dies-irae/." .; cd partituuri; $(python3 -c 'import lilypond; print(lilypond.executable())') -s score.ly
    cd "$T"; python3 sovitus.py; cp dies.mid "$O/dies-irae.mid"; cp kuoro.txt "$O/dies-irae.txt"; cp "$R/sovitukset/sotarumpu.cfg" "$O/dies-irae.mid.cfg"
    soita dies-irae dies-irae-soittimet.wav .32 .85 .13; kuoro dies-irae -10;;
  paholaisen-trilli) python3 "$R/sovitukset/$t/trilli.py"; cp $t.mid "$O/"; cp kuoro.txt "$O/$t.txt"
    soita $t $t-soittimet.wav .35 .8 .2; kuoro $t -17;;
  verdi-dies-irae) [ -d v ] || git clone -q https://github.com/tuomas2/verdi-requiem v; git -C v checkout -q 24e5425
    python3 "$R/sovitukset/$t/sovitus.py" v/johdetut/02-Verdi-Dies_irae-kasin.mxl; cp $t.mid "$O/"; cp kuoro.txt "$O/$t.txt"; cp "$R/sovitukset/$t/rummut.cfg" "$O/$t.mid.cfg"
    soita $t $t-soittimet.wav .34 .88 .13; kuoro $t -8.5 tasaa;;
  vihreahiha) python3 "$R/sovitukset/$t/$t.py"; cp $t.mid "$O/"; cp kuoro.txt "$O/$t.txt"
    soita $t $t-soittimet.wav .32 .78 .2; kuoro $t -8.5;;
  vuodenajat) (unset CC; "$R/sovitukset/vuodenajat/tee.sh" "$M");;
  *) python3 "$R/sovitukset/soittimet/$t.py"; cp "$t.mid" "$O/"; soita "$t" "$t.wav" .28 .7 .28;;
  esac
done
