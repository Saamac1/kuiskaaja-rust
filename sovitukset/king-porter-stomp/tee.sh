#!/bin/sh
# ./sovitukset/king-porter-stomp/tee.sh MIDISIDIOUS-KANSIO   (tulos: target/sovitukset/king-porter-stomp.wav)
# Tarvitaan python3 ja C-kääntäjä. Midisidiousissa pitää olla popjazz-pankki.
set -e
MIDISIDIOUS=$(cd "${1:?midisidious-kansio}" && pwd); export MIDISIDIOUS PYTHONDONTWRITEBYTECODE=1
D=$(cd "$(dirname "$0")" && pwd); O=$(cd "$D/../.." && pwd)/target/sovitukset; T=$O/tyo/king-porter-stomp
rm -rf "$T"; mkdir -p "$T"; cd "$T"
python3 "$D/nuotti.py" > soinnut.txt; python3 "$D/sovitus.py"
python3 "$MIDISIDIOUS/tools/render.py" king-porter-stomp.mid -o "$O/king-porter-stomp.wav" --bank popjazz --reverb 0.2 --room 0.5
