#!/bin/sh
# Debussy: Nocturnes.  nocturnes/tee.sh MIDISIDIOUS-KANSIO  -> target/sovitukset/nocturnes/debussy-nocturnes.mp3 ja osien MIDIt (vain soittimet)
# Tarvitaan python3, cargo, C-kääntäjä ja ffmpeg. nuotit.json.gz: sävelet ja voimakkuusmerkit luettu koneellisesti partituurista ja korjattu käsin.
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); V=$(cd "$(dirname "$0")" && pwd); R=$(cd "$V/../.." && pwd); O=$R/target/sovitukset/nocturnes; mkdir -p "$O"
(cd "$R"; cargo build -q --release --example luurankokuoro); cd "$O"; gunzip -c "$V/nuotit.json.gz" > nuotit.json
export PYTHONPATH="$V/.." PYTHONDONTWRITEBYTECODE=1
L=
for q in N:-21.5:soitin:1-nuages F:-17.5:soitin:2-fetes S:-19:mix:3-sirenes; do
  o=${q%%:*}; n=${q##*:}; q=${q#*:}; T=${q%%:*}; q=${q#*:}; w=${q%%:*}; mkdir -p $o
  (cd $o; python3 "$V/sovitus.py" ../nuotit.json $o); cp $o/osa.mid debussy-$n.mid; cp $o/osa.mid.cfg debussy-$n.mid.cfg
  (cd "$M"; CC="$V/../cc.sh" python3 tools/render.py "$O/$o/osa.mid" -o "$O/$o/soitin.wav" --bank fantasy --reverb .3 --room .82 --level .12)
  [ $o != S ] || (cd S; "$R/target/release/examples/luurankokuoro" kuoro.txt soitin.wav mix.wav -16.5 tasaa)
  I=$(ffmpeg -hide_banner -nostats -i $o/$w.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{x=$2} END{print x}'); G=$(python3 -c "print(round($T-($I),2))")
  ffmpeg -loglevel error -y -i $o/$w.wav -af "volume=${G}dB,alimiter=limit=0.87:attack=4:release=90:level=false,areverse,silenceremove=start_periods=1:start_threshold=-65dB,areverse,apad=pad_dur=2.5" $o/valmis.wav
  L="$L -i $o/valmis.wav"
done
ffmpeg -loglevel error -y $L -filter_complex "[0:a][1:a][2:a]concat=n=3:v=0:a=1" -b:a 160k -metadata title="Debussy: Nocturnes (Nuages, Fêtes, Sirènes)" -metadata artist="midisidious ja luurankokuoro" debussy-nocturnes.mp3
