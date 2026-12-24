#!/bin/sh
# Beethovenin Myrsky (op. 31 nro 2): myrsky/tee.sh MIDISIDIOUS-KANSIO  -> target/sovitukset/myrsky/myrsky.mp3
# Nuotit haetaan ensimmäisellä kerralla: https://github.com/craigsapp/beethoven-piano-sonatas (Craig Stuart Sapp).
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); V=$(cd "$(dirname "$0")" && pwd); R=$(cd "$V/../.." && pwd); O=$R/target/sovitukset/myrsky; mkdir -p "$O"; cd "$O"
export PYTHONPATH="$V/.." PYTHONDONTWRITEBYTECODE=1
[ -d kern ] || git clone -q --depth 1 https://github.com/craigsapp/beethoven-piano-sonatas kern
python3 "$V/lue.py" kern/kern nuotit.json
(cd "$R" && cargo build -q --release --example luurankokuoro)
L=
for o in 1 2 3; do
  mkdir -p $o; (cd $o; python3 "$V/sovitus.py" ../nuotit.json $o)
  (cd "$M"; CC="$V/../cc.sh" python3 tools/render.py "$O/$o/osa.mid" -o "$O/$o/soitin.wav" --bank fantasy --reverb .36 --room .84 --level .2)
  (cd $o; "$R/target/release/examples/luurankokuoro" kuoro.txt soitin.wav osa.wav ${KUORO:--12.5} tasaa)
  case $o in 1) T=-17;; 2) T=-20.5;; *) T=-17.5;; esac
  I=$(ffmpeg -hide_banner -i $o/osa.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{x=$2} END{print x}')
  G=$(python3 -c "print(round($T-($I),2))")
  ffmpeg -loglevel error -y -i $o/osa.wav -af "volume=${G}dB,alimiter=limit=0.87:attack=4:release=90:level=false,areverse,silenceremove=start_periods=1:start_threshold=-62dB,areverse,apad=pad_dur=1.2" $o/valmis.wav
  L="$L -i $o/valmis.wav"
done
ffmpeg -loglevel error -y $L -filter_complex "[0:a][1:a][2:a]concat=n=3:v=0:a=1" -b:a 160k -metadata title="Beethoven: Myrsky, op. 31 nro 2" -metadata artist="Kuiskaaja ja midisidious" myrsky.mp3
