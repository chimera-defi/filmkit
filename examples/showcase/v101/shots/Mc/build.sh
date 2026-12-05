#!/usr/bin/env bash
# Shot M_c build (new; M.mp4 untouched). Run from the film folder: bash shots/Mc/build.sh   (free; no generation)
set -euo pipefail
KIT=${KIT:?set KIT to the film-kit checkout}; P=shots/Mc/proj; TMP=$(mktemp -d)
python3 - <<PY
import json
L=json.load(open('shots/M/credits_lines.json'))['lines']
open('$P/lib/credits.js','w').write('window.CREDITS='+json.dumps(L)+';\n')
PY
export PYTHONPATH=$KIT
bash $KIT/filmkit/canvas/render.sh $P $TMP/m.mp4 3
ffmpeg -y -loglevel error -i $TMP/m.mp4 -frames:v 192 -r 24 -c:v libx264 -crf 12 -pix_fmt yuv420p -an build/v5/M_c.mp4
rm -rf $TMP
