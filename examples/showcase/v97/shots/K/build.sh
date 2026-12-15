#!/usr/bin/env bash
# From the film folder: KIT=<film-kit-live path> bash shots/K/build.sh
set -euo pipefail
export PYTHONPATH=$KIT; PW=$(python3 -m filmkit pw || true); export PW
python3 -m filmkit shader bundle shots/K lake fbm atmosphereSky volumeStep phaseHG waterWaveD fresnelDielectric tonemapNeutral
bash $KIT/filmkit/canvas/render.sh shots/K shots/K/raw.mp4 4
ffmpeg -y -i shots/K/raw.mp4 -c:v libx264 -crf 12 -pix_fmt yuv420p -r 24 -an build/v4/K.mp4
