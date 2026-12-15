#!/usr/bin/env bash
# render.sh PROJECT_DIR out.mp4 [jobs=3] [scale=1] [render.js options]: pooled full-film render
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; DIR=$(realpath "$1"); OUT=$(realpath -m "$2"); JOBS=${3:-3}; SCALE=${4:-1}
if [ -z "${PW:-}" ]; then PW=$(PYTHONPATH="$HERE/../.." python3 -m filmkit pw 2>/dev/null || true); export PW; fi   # Playwright not on node's path
RT=${FK_JS:-$(command -v bun || command -v node)}
"$RT" "$HERE/render.js" --project "$DIR" --prep   # clips and blur copies, once (stamped: a no-op when current)
exec "$RT" "$HERE/render.js" --project "$DIR" --out "$OUT" --jobs "$JOBS" --scale "$SCALE" "${@:5}"
