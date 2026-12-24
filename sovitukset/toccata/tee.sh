#!/bin/sh
# Bachin Toccata ja fuuga BWV 565: toccata/tee.sh MIDISIDIOUS-KANSIO  -> target/sovitukset/toccata/toccata.mp3
# Nuotit haetaan Mutopiasta ensimmäisellä kerralla (CC0). Tarvitaan pip install lilypond.
set -e
M=$(cd "${1:?midisidious-kansio}" && pwd); V=$(cd "$(dirname "$0")" && pwd); R=$(cd "$V/../.." && pwd); O=$R/target/sovitukset/toccata; mkdir -p "$O"; cd "$O"
export PYTHONPATH="$V/.." PYTHONDONTWRITEBYTECODE=1; P=ftp/BachJS/BWV565/ToccataFugue
if [ ! -f nuotit.json ]; then
  [ -d mutopia ] || { git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/MutopiaProject/MutopiaProject mutopia
    git -C mutopia sparse-checkout set --no-cone $P/; git -C mutopia checkout -q; }
  python3 "$V/pura.py" mutopia/$P/ToccataFugue.ly nuotit.json; fi
python3 "$V/sovitus.py" nuotit.json
(cd "$R" && cargo build -q --release --example luurankokuoro)
(cd "$M"; CC="$V/../cc.sh" python3 tools/render.py "$O/osa.mid" -o "$O/soitin.wav" --bank fantasy --reverb .42 --room .92 --level .17)
"$R/target/release/examples/luurankokuoro" kuoro.txt soitin.wav osa.wav ${KUORO:--11.5} tasaa
I=$(ffmpeg -hide_banner -i osa.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{x=$2} END{print x}')
G=$(python3 -c "print(round(-16.5-($I),2))")
ffmpeg -loglevel error -y -i osa.wav -af "volume=${G}dB,alimiter=limit=0.87:attack=4:release=90:level=false" -b:a 160k -metadata title="Bach: Toccata ja fuuga d-molli BWV 565" -metadata artist="Kuiskaaja ja midisidious" toccata.mp3
