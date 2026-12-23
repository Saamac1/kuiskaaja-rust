#!/bin/sh
# render.py:n C-kääntäjä: enemmän samanaikaisia ääniä kuin peleissä (40), ettei soivia ääniä katkaista
exec cc -DMDS_VOICES=128 -DMDS_STRINGS=64 "$@"
