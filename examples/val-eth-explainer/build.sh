#!/usr/bin/env bash
# build.sh: layout → render (FilmKit canvas) → mux — val-eth-explainer 75s 854x480
set -euo pipefail
cd "$(dirname "$0")"
KIT=$(cd ../.. && pwd)
mkdir -p out build
export PYTHONPATH=$KIT

python3 make.py "$@"

JOBS=${JOBS:-$(nproc)}
SCALE=${SCALE:-1}   # 854x480 is native 480p; pass SCALE=0.5 for a draft 428x240 (rounded to even dimensions)
OUT=${OUT:-out/val-eth-explainer-480p.mp4}
RAW=${RAW:-out/raw.mp4}
X264="-crf 20 -maxrate 6M -bufsize 12M -preset medium"

bash "$KIT/filmkit/canvas/render.sh" build "$RAW" "$JOBS" "$SCALE" --x264 "$X264"

# No audio for this cut — silent explainer; add music separately if needed
ffmpeg -y -loglevel error -i "$RAW" \
  -c:v copy -movflags +faststart "$OUT"

echo "Done: $OUT"
ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,r_frame_rate,duration -of compact "$OUT"
