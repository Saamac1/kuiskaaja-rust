#!/bin/sh
# Kuten ../cc.sh, mutta mdswav.c:n 10 minuutin yläraja nostetaan 30 minuuttiin (Totentanz kestää 15,5 min).
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
for a in "$@"; do
  shift
  case $a in */mdswav.c) sed 's/rate \* 600L/rate * 1800L/' "$a" > "$T/mdswav.c"; a=$T/mdswav.c;; esac
  set -- "$@" "$a"
done
cc -DMDS_VOICES=128 -DMDS_STRINGS=64 "$@"
