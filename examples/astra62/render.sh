#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
mkdir -p out
[ -f out/track.wav ] || bash audio/make.sh
python3 -m filmkit.timeline timeline.json
python3 render.py
