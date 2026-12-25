#!/bin/sh
# Kimalaisen lento: kimalainen/tee.sh MIDISIDIOUS-KANSIO [chiptune|tekno [RUUDUT]]  -> target/sovitukset/kimalainen[-VERSIO]/kimalainen[-VERSIO].mp3
# chiptune on kuiva, ilman kaikua, tekno käyttää kaikua lähinnä suvannoissa; RUUDUT = kuudestoistaosan pituus 50 Hz:n ruutuina (oletus 4, teknossa 5; pienempi on nopeampi)
# Nuotit haetaan ensimmäisellä kerralla julkisesta ABC-kokoelmasta (nokkahuilu ja piano; kokoelmassa ei lisenssimerkintää).
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); V=$(cd "$(dirname "$0")" && pwd); R=$(cd "$V/../.." && pwd); N=kimalainen; B="--bank fantasy --reverb .2 --room .7"
[ -n "$2" ] && { N=kimalainen-$2; B="--bank chiptune --reverb 0 --frame-rate 50"; }
[ "$2" = tekno ] && B="$B --level .12 --reverb .34 --room .88"   # basari tarvitsee tilaa; kaiku lähinnä suvannoissa
O=$R/target/sovitukset/$N; mkdir -p "$O"; cd "$O"
export PYTHONPATH="$V/.." PYTHONDONTWRITEBYTECODE=1; P=database/abc/QmTJ3UYsbYxXRWfQFyTcLRkpqQ3mbnMTeSabREMfYFsaaa.abc
if [ ! -f nuotit.json ]; then
  [ -d abc ] || { git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/baobach/abc_search abc
    git -C abc sparse-checkout set --no-cone /$P; git -C abc checkout -q; }
  python3 "$V/pura.py" abc/$P nuotit.json; fi
python3 "$V/sovitus.py" nuotit.json $2 $3
(cd "$M"; CC="$V/../cc.sh" python3 tools/render.py "$O/osa.mid" -o "$O/soitin.wav" --level .17 $B)
I=$(ffmpeg -hide_banner -i soitin.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{x=$2} END{print x}')
G=$(python3 -c "print(round(-16.5-($I),2))")
ffmpeg -loglevel error -y -i soitin.wav -af "volume=${G}dB,alimiter=limit=0.87:attack=4:release=90:level=false" -b:a 160k -metadata title="Rimski-Korsakov: Kimalaisen lento${2:+ ($2)}" -metadata artist="midisidious" $N.mp3
