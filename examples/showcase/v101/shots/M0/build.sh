#!/usr/bin/env bash
# Shot M0 build (new). Run from the film folder: python3 shots/M0/make_gull.py; bash shots/M0/build.sh
set -euo pipefail
KIT=${KIT:?set KIT to the film-kit checkout}; TMP=$(mktemp -d); export PYTHONPATH=$KIT
cp shots/Mc/proj/lib/theatre.js shots/M0/proj/lib/theatre.js
bash $KIT/filmkit/canvas/render.sh shots/M0/proj $TMP/m.mp4 2
ffmpeg -y -loglevel error -i $TMP/m.mp4 -frames:v 48 -r 24 -c:v libx264 -crf 12 -pix_fmt yuv420p -an build/v4/M0.mp4
rm -rf $TMP
