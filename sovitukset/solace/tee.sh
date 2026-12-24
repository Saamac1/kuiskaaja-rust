#!/bin/sh
# ./sovitukset/solace/tee.sh MIDISIDIOUS-KANSIO   (tulos: target/sovitukset/solace.wav)
# Tarvitaan python3 (pip install lilypond mido) ja C-kääntäjä. Midisidiousissa pitää olla popjazz-pankki.
set -e
MIDISIDIOUS=$(cd "${1:?midisidious-kansio}" && pwd); export MIDISIDIOUS PYTHONDONTWRITEBYTECODE=1
D=$(cd "$(dirname "$0")" && pwd); O=$(cd "$D/../.." && pwd)/target/sovitukset; T=$O/tyo/solace
rm -rf "$T"; mkdir -p "$T/src"; cp "$D"/nuotti/*.ly "$T/src"
(cd "$T/src" && python3 "$D/pura.py")
cd "$T"; python3 "$D/sovitus.py"
python3 "$MIDISIDIOUS/tools/render.py" solace.mid -o "$O/solace.wav" --bank popjazz --reverb 0.24 --room 0.6
