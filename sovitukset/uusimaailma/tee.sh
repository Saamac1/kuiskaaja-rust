#!/bin/sh
# Dvořák: sinfonia nro 9 "Uudesta maailmasta".  uusimaailma/tee.sh MIDISIDIOUS-KANSIO  -> target/sovitukset/uusimaailma/uusimaailma.mp3 ja osien MIDIt
# Tarvitaan python3 (pip install lilypond, testattu 2.25.12), git, C-kääntäjä ja ffmpeg. Nuotit haetaan Mutopiasta ensimmäisellä kerralla (Keith OHara, CC BY-SA 4.0).
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); V=$(cd "$(dirname "$0")" && pwd); O=$(cd "$V/../.." && pwd)/target/sovitukset/uusimaailma; mkdir -p "$O"; cd "$O"
export PYTHONPATH="$V/.." PYTHONDONTWRITEBYTECODE=1; P=ftp/DvorakA/O95/Sym9/Sym9-lys
if [ ! -f nuotit.json ]; then
  [ -d mutopia ] || { git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/MutopiaProject/MutopiaProject mutopia
    git -C mutopia sparse-checkout set --no-cone /$P; git -C mutopia checkout -q; }
  rm -rf ly; cp -r mutopia/$P ly; (cd ly; python3 "$V/stemmat.py"); python3 "$V/pura.py" ly nuotit.json >/dev/null
fi
L=
for q in A:-17.5:1-adagio L:-21.5:2-largo S:-18.5:3-scherzo F:-16.5:4-finaali; do
  o=${q%%:*}; n=${q##*:}; T=${q#*:}; T=${T%%:*}; mkdir -p $o
  (cd $o; python3 "$V/sovitus.py" ../nuotit.json $o); cp $o/osa.mid uusimaailma-$n.mid; cp $o/osa.mid.cfg uusimaailma-$n.mid.cfg
  (cd "$M"; CC="$V/../cc.sh" python3 tools/render.py "$O/$o/osa.mid" -o "$O/$o/soitin.wav" --bank fantasy --reverb .3 --room .82 --level .12)
  I=$(ffmpeg -hide_banner -i $o/soitin.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{x=$2} END{print x}'); G=$(python3 -c "print(round($T-($I),2))")
  ffmpeg -loglevel error -y -i $o/soitin.wav -af "volume=${G}dB,alimiter=limit=0.87:attack=4:release=90:level=false,areverse,silenceremove=start_periods=1:start_threshold=-65dB,areverse,apad=pad_dur=2" $o/valmis.wav
  L="$L -i $o/valmis.wav"
done
ffmpeg -loglevel error -y $L -filter_complex "[0:a][1:a][2:a][3:a]concat=n=4:v=0:a=1" -b:a 160k -metadata title="Dvořák: Sinfonia nro 9, Uudesta maailmasta" -metadata artist="midisidious" uusimaailma.mp3
