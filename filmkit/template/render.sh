#!/usr/bin/env bash
# render.sh [out.mp4] [jobs=<cpu-capped default>] [scale=1]: parallel chunks, frame-count checked; out.mp4 is relative to where you run it
K=${FILMKIT_HOME:-$(python3 -c 'import filmkit,pathlib;print(pathlib.Path(filmkit.__file__).resolve().parents[1])' 2>/dev/null)}
[ -n "$K" ] || { echo "set FILMKIT_HOME to your film-kit checkout or run via \`python3 -m filmkit make\`"; exit 1; }
set -e; O=${1:-}; [ -z "$O" ] || [ "${O#/}" != "$O" ] || O=$PWD/$O
cd "$(dirname "$0")"
O=${O:-$PWD/out/film.mp4}; O=$(realpath -m -s -- "$O" && printf x); O=${O%x}; O=${O%$'\n'}
P=; R=${O#/}
while [ -n "$R" ]; do
  c=${R%%/*}
  if [ "$c" = "$R" ]; then R=; else R=${R#*/}; fi
  [ -n "$c" ] || continue
  P="$P/$c"
  [ ! -L "$P" ] || { echo "refusing symlinked output path: $O" >&2; exit 1; }
done
if [ -z "${PW:-}" ]; then PW=$(PYTHONPATH=$K python3 -m filmkit pw 2>/dev/null || true); export PW; fi
bash "$K/filmkit/canvas/render.sh" . "$O" "${2:-}" "${3:-1}"
