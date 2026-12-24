#!/bin/sh
# ./sovitukset/sentraali/tee.sh MIDISIDIOUS-KANSIO   (tulokset: target/sovitukset)
# Tarvitaan python3 (numpy, scipy), C-kääntäjä, cargo ja ffmpeg. Midisidiousissa pitää olla popjazz-pankki.
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd)
D=$(cd "$(dirname "$0")" && pwd); R=$(cd "$D/../.." && pwd); O=$R/target/sovitukset; T=$O/tyo/sentraali
export PYTHONDONTWRITEBYTECODE=1 LAUSU=$R/target/release/examples/lausu
(cd "$R" && cargo build -q --release --example lausu)
mkdir -p "$T"; cd "$T"
python3 "$D/jazz.py"; python3 "$D/sovitus.py"
python3 "$M/tools/render.py" "$T/hello-central.mid" -o "$O/hello-central.wav" --bank popjazz --reverb 0.24 --room 0.6
python3 "$M/tools/render.py" "$T/sentraali-urut.mid" -o tausta.wav --bank popjazz --reverb 0.3 --room 0.72
python3 "$D/sovitus.py" mix
ffmpeg -loglevel error -y -f f32le -ar 44100 -ac 2 -i sentraali-kuiskaus.f32 "$O/sentraali-kuiskaus.wav"
echo "valmis: $O/sentraali-kuiskaus.wav ja $O/hello-central.wav"
