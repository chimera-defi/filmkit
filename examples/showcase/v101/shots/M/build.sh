#!/usr/bin/env bash
# Shot M build. Run from the film folder: bash shots/M/build.sh   (free: no generation)
set -euo pipefail
KIT=${KIT:-../film-kit-live}   # kit checkout next to the film folder
P=shots/M/proj; TMP=$(mktemp -d)
python3 shots/M/make_sil.py >/dev/null; python3 shots/M/make_sit.py >/dev/null
python3 - <<PY
import json
L=json.load(open('shots/M/credits_lines.json'))['lines']
open('$P/lib/credits.js','w').write('window.CREDITS='+json.dumps(L)+';\n')
PY
export PYTHONPATH=$KIT
bash $KIT/filmkit/canvas/render.sh $P $TMP/shadow.mp4 3
python3 shots/M/compose.py $TMP/shadow.mp4 build/v4/M.mp4
rm -rf $TMP
