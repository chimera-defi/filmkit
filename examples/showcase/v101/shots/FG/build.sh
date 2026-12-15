#!/usr/bin/env bash
# Build F.mp4 (168 frames) and G.mp4 (192 frames). Run from the film folder: KIT=<film-kit-live checkout> bash shots/FG/build.sh
set -euo pipefail
: "${KIT:?set KIT}"; export PYTHONPATH="$KIT"; PW=$(python3 -m filmkit pw || true); export PW
D=shots/FG; mkdir -p build/v4; TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
node "$KIT/filmkit/canvas/render.js" --project $D --prep
pids=()
for r in "F 0 55" "F 56 111" "F 112 167" "G 168 231" "G 232 295" "G 296 359"; do set -- $r
  node "$KIT/filmkit/canvas/render.js" --project $D --out "$TMP/$1_$2.mp4" --from $2 --to $3 & pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
for s in F G; do
  ls "$TMP"/${s}_*.mp4 | sort -t_ -k2 -n | sed "s/^/file '/;s/$/'/" > "$TMP/$s.list"
  ffmpeg -y -loglevel error -f concat -safe 0 -i "$TMP/$s.list" -c:v libx264 -pix_fmt yuv420p -crf 12 -preset slow -r 24 build/v4/$s.mp4
  echo "$s frames: $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 build/v4/$s.mp4)"
done
