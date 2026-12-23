#!/usr/bin/env bash
# render.sh PROJECT_DIR out.mp4 [jobs=<cpu-capped default>] [scale=1] [render.js options]: pooled full-film render
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; DIR=$(realpath "$1"); OUT=$(realpath -m "$2"); SCALE=${4:-1}
CAP=$(python3 -c 'import os;print(min(3,max(1,os.cpu_count() or 1)))' 2>/dev/null || echo 3)
JOBS=${3:-$CAP}
LOCKF="${TMPDIR:-/tmp}/filmkit-render-$(id -u 2>/dev/null || echo 0).lock"
if [ -z "${FK_RENDER_LOCK_HELD:-}" ] && [ "${FK_RENDER_LOCK:-on}" != "off" ] && command -v flock >/dev/null 2>&1; then
  flock -n "$LOCKF" true 2>/dev/null || echo "waiting for render lock (pid $$)"
  SELF=$(readlink -f "$0" 2>/dev/null || printf '%s' "$0")
  exec flock -o "$LOCKF" env FK_RENDER_LOCK_HELD=1 bash "$SELF" "$@"
fi
if [ -z "${PW:-}" ]; then PW=$(PYTHONPATH="$HERE/../.." python3 -m filmkit pw 2>/dev/null || true); export PW; fi   # Playwright not on node's path
RT=${FK_JS:-$(command -v bun || command -v node)}
"$RT" "$HERE/render.js" --project "$DIR" --prep   # clips and blur copies, once (stamped: a no-op when current)
exec "$RT" "$HERE/render.js" --project "$DIR" --out "$OUT" --jobs "$JOBS" --scale "$SCALE" "${@:5}"
