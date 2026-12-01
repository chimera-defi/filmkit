#!/usr/bin/env bash
# render.sh PROJECT_DIR out.mp4 [jobs=3] [scale=1]: parallel chunks via render.js, ffmpeg concat, frame-count check
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; DIR=$(realpath "$1"); OUT=$(realpath -m "$2"); JOBS=${3:-3}; SCALE=${4:-1}
[ -n "${PW:-}" ] || export PW=$(PYTHONPATH="$HERE/../.." python3 -m filmkit pw 2>/dev/null || true)   # Playwright not on node's path
TOTAL=$(node -p "const t=require('$DIR/timeline.json');Math.round(t.duration*t.fps)")
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT; PER=$(( (TOTAL + JOBS - 1) / JOBS ))
node "$HERE/render.js" --project "$DIR" --prep
pids=(); : > "$TMP/list"
for (( i=0; i<JOBS; i++ )); do
  a=$(( i * PER )); b=$(( a + PER - 1 )); (( b >= TOTAL )) && b=$(( TOTAL - 1 )); (( a > b )) && break
  echo "file '$TMP/c$i.mp4'" >> "$TMP/list"
  node "$HERE/render.js" --project "$DIR" --out "$TMP/c$i.mp4" --from $a --to $b --scale "$SCALE" & pids+=($!)
done
for p in "${pids[@]}"; do wait "$p" || { echo "chunk failed"; exit 1; }; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$TMP/list" -c copy "$OUT"
N=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$OUT")
N=${N%%,*}   # some ffprobe builds print "90," (an empty side-data column)
[[ "$N" == "$TOTAL" ]] || { echo "FRAME COUNT MISMATCH: expected $TOTAL, got $N"; exit 1; }
echo "ok: $N frames, as expected"
