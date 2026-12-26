#!/usr/bin/env bash
# render.sh PROJECT_DIR out.mp4 [jobs=<cpu-capped default>] [scale=1] [render.js options]: pooled full-film render
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; DIR=$(realpath "$1"); OUT=$(realpath -m -s "$2"); SCALE=${4:-1}
CAP=$(python3 -c 'import os;print(min(3,max(1,os.cpu_count() or 1)))' 2>/dev/null || echo 3)
JOBS=${3:-$CAP}
p=$OUT
while [ "$p" != / ]; do
  if [ -L "$p" ]; then echo "render.sh: refusing symlinked output path $OUT" >&2; exit 2; fi
  p=${p%/*}; [ -n "$p" ] || p=/
done
LOCKF="${TMPDIR:-/tmp}/filmkit-render-$(id -u 2>/dev/null || echo 0).lock"
if [ -z "${FK_RENDER_LOCK_HELD:-}" ] && [ "${FK_RENDER_LOCK:-on}" != "off" ] && command -v flock >/dev/null 2>&1; then
  python3 - "$LOCKF" "$(id -u)" <<'PYLOCK'
import os, stat, sys
path, uid = sys.argv[1], int(sys.argv[2])
try:
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
except OSError as e:
    raise SystemExit(f"filmkit: unsafe render lock file {path}: {e.strerror}")
try:
    st = os.fstat(fd)
    if st.st_uid != uid or not stat.S_ISREG(st.st_mode):
        raise SystemExit(f"filmkit: unsafe render lock file {path}")
    if stat.S_IMODE(st.st_mode) & 0o077:
        os.fchmod(fd, 0o600)
finally:
    os.close(fd)
PYLOCK
  flock -n "$LOCKF" true 2>/dev/null || echo "waiting for render lock (pid $$)"
  SELF=$(readlink -f "$0" 2>/dev/null || printf '%s' "$0")
  exec flock -o "$LOCKF" env FK_RENDER_LOCK_HELD=1 bash "$SELF" "$@"
fi
if [ -z "${PW:-}" ]; then PW=$(PYTHONPATH="$HERE/../.." python3 -m filmkit pw 2>/dev/null || true); export PW; fi   # Playwright not on node's path
RT=${FK_JS:-$(command -v bun || command -v node)}
"$RT" "$HERE/render.js" --project "$DIR" --prep   # clips and blur copies, once (stamped: a no-op when current)
exec "$RT" "$HERE/render.js" --project "$DIR" --out "$OUT" --jobs "$JOBS" --scale "$SCALE" "${@:5}"
