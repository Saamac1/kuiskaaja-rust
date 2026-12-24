#!/bin/sh
# Vivaldin vuodenajat: vuodenajat/tee.sh MIDISIDIOUS-KANSIO [spring summer autumn winter]  -> target/sovitukset/vuodenajat/*.mp3
# Tarvitaan python3, cargo, ffmpeg ja pip install lilypond. Partituurit haetaan Mutopiasta (GitHub) ensimmäisellä kerralla.
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); shift
V=$(cd "$(dirname "$0")" && pwd); R=$(cd "$V/../.." && pwd); O=$R/target/sovitukset/vuodenajat; mkdir -p "$O"; cd "$O"
export PYTHONPATH="$V/.." PYTHONDONTWRITEBYTECODE=1
if [ ! -f nuotit.json ]; then
  [ -d mutopia ] || { git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/MutopiaProject/MutopiaProject mutopia
    git -C mutopia sparse-checkout set --no-cone ftp/VivaldiA/O8/; git -C mutopia checkout -q; }
  python3 "$V/pura.py" mutopia/ftp/VivaldiA/O8; fi
(cd "$R" && cargo build -q --release --example luurankokuoro)
for v in ${*:-spring summer autumn winter}; do
  L=
  for n in 1 2 3; do
    o=$v$n; mkdir -p $o
    (cd $o; python3 "$V/sovitus.py" ../nuotit.json $o
     cd "$M"; CC="$V/../cc.sh" python3 tools/render.py "$O/$o/osa.mid" -o "$O/$o/soitin.wav" --bank fantasy --reverb .34 --room .8 --level .2)
    (cd $o; "$R/target/release/examples/luurankokuoro" kuoro.txt soitin.wav osa.wav -12.5 tasaa)
    # osien keskinäiset voimakkuudet (LUFS): hitaat osat hiljempaa, myrskyt kovempaa
    case $o in spring2|autumn2) T=-21;; winter2) T=-19.5;; summer2) T=-20;; summer1|winter1|winter3) T=-18;; summer3) T=-16;; *) T=-17;; esac
    I=$(ffmpeg -hide_banner -i $o/osa.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{x=$2} END{print x}')
    G=$(python3 -c "print(round($T-($I),2))")
    ffmpeg -loglevel error -y -i $o/osa.wav -af "volume=${G}dB,alimiter=limit=0.87:attack=4:release=90:level=false,areverse,silenceremove=start_periods=1:start_threshold=-62dB,areverse,apad=pad_dur=1.1" $o/valmis.wav
    L="$L -i $o/valmis.wav"
  done
  ffmpeg -loglevel error -y $L -filter_complex "[0:a][1:a][2:a]concat=n=3:v=0:a=1" -b:a 160k "vuodenajat-$v.mp3"
done
