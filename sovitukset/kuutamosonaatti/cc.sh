#!/bin/sh
# paljon ääniä: pedaali pitää sävelet soimassa
exec cc -DMDS_VOICES=192 -DMDS_STRINGS=192 "$@"
