#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
mkdir -p out
if [ ! -f out/track.wav ] || [ timeline.json -nt out/track.wav ] || [ audio/score.py -nt out/track.wav ] || [ audio/make.sh -nt out/track.wav ]; then
  bash audio/make.sh
fi
python3 -m filmkit.timeline timeline.json
python3 render.py
