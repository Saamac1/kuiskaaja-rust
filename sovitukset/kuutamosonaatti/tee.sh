#!/bin/sh
# Beethovenin Kuutamosonaatti (op. 27 nro 2): sovitukset/kuutamosonaatti/tee.sh MIDISIDIOUS-KANSIO
#   -> target/sovitukset/kuutamosonaatti/kuutamosonaatti-N-OSA.mp3 (ja kuutamo-N.mid)
# Nuotit haetaan ensimmäisellä kerralla: https://github.com/craigsapp/beethoven-piano-sonatas (Craig Stuart Sapp).
# Tarvitaan python3, C-kääntäjä ja ffmpeg. Midisidiousissa pitää olla uusi GM-flyygeli (decay_key, d4e2a8b).
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); V=$(cd "$(dirname "$0")" && pwd); O=$(cd "$V/../.." && pwd)/target/sovitukset/kuutamosonaatti
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$O"; cd "$O"
[ -d kern ] || git clone -q https://github.com/craigsapp/beethoven-piano-sonatas kern
git -C kern checkout -q 2d6627b8a2b085145b2be48e640fbb993771542b
python3 "$V/sovitus.py" kern/kern .
tee_osa() {   # numero, nimi, äänekkyys (LUFS)
  CC="$V/cc.sh" python3 "$M/tools/render.py" kuutamo-$1.mid -o $1.wav
  I=$(ffmpeg -hide_banner -nostats -i $1.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/^ *I:/{x=$2} END{print x}')
  G=$(python3 -c "print(round($3-($I),2))")
  ffmpeg -loglevel error -y -i $1.wav -af "volume=${G}dB,aresample=176400,alimiter=limit=0.84:attack=3:release=80:level=false,aresample=44100" \
    -b:a 192k -metadata title="Kuutamosonaatti, osa $1" -metadata composer="Ludwig van Beethoven" kuutamosonaatti-$1-$2.mp3
}
tee_osa 1 adagio-sostenuto -23
tee_osa 2 allegretto -21.5
tee_osa 3 presto-agitato -19.5
