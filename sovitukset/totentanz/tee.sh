#!/bin/sh
# Liszt: Totentanz.  totentanz/tee.sh MIDISIDIOUS-KANSIO TOTENTANZ.mxl [chiptune [NOPEUS]]  -> target/sovitukset/totentanz[-chiptune]/totentanz[-chiptune].mp3 (chiptune on kuiva, ilman kaikua, ja oletuksena 1,25 kertaa nopeampi)
# Nuotit: https://musescore.com/user/2749876/scores/3169401 (PhilTA), lataa itse MusicXML-muodossa (.mxl); ne eivät ole repossa.
set -e
[ $# -ge 2 ] || { sed -n 2,3p "$0"; exit 2; }
M=$(cd "$1" && pwd); X=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
V=$(cd "$(dirname "$0")" && pwd); R=$(cd "$V/../.." && pwd); N=totentanz; B="--bank fantasy --reverb .36 --room .84"; K="-12.5 tasaa"
[ "$3" = chiptune ] && { N=totentanz-chiptune; B="--bank chiptune --reverb 0 --frame-rate 50"; K="-9 tasaa kuiva"; }
O=$R/target/sovitukset/$N; mkdir -p "$O"; cd "$O"
export PYTHONPATH="$V/.." PYTHONDONTWRITEBYTECODE=1
python3 "$V/lue.py" "$X" nuotit.json
python3 "$V/sovitus.py" nuotit.json $3 $4
(cd "$R" && cargo build -q --release --example luurankokuoro)
for x in orkesteri piano; do (cd "$M"; CC="$V/cc.sh" python3 tools/render.py "$O/$x.mid" -o "$O/$x.wav" $B --level .16); done
ffmpeg -loglevel error -y -i orkesteri.wav -i piano.wav -filter_complex "[0][1]amix=inputs=2:duration=longest:normalize=0" soitin.wav
"$R/target/release/examples/luurankokuoro" kuoro.txt soitin.wav osa.wav $K
I=$(ffmpeg -hide_banner -i osa.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{x=$2} END{print x}')
G=$(python3 -c "print(round(-16.5-($I),2))")
ffmpeg -loglevel error -y -i osa.wav -af "volume=${G}dB,alimiter=limit=0.87:attack=4:release=90:level=false" -b:a 160k -metadata title="Liszt: Totentanz${3:+ ($3)}" -metadata artist="Kuiskaaja ja midisidious" $N.mp3
