#!/usr/bin/env bash
# strip.sh [film.mp4] [ref.mp4]: 4 fps timestamped strip -> review/strip.jpg; with a ref also review/compare.jpg.
# Paths are relative to where you run it; no film.mp4 -> out/film.mp4 of this film.
K=${FILMKIT_HOME:-$(python3 -c 'import filmkit,pathlib;print(pathlib.Path(filmkit.__file__).resolve().parents[1])' 2>/dev/null)}
[ -n "$K" ] || { echo "set FILMKIT_HOME to your film-kit checkout or run via \`python3 -m filmkit make\`"; exit 1; }
set -e; A=(); for p in "$@"; do [ "${p#/}" != "$p" ] || p=$PWD/$p; A+=("$p"); done
cd "$(dirname "$0")/.."; IN=${A[0]:-out/film.mp4}
[ ! -L review ] || { echo "refusing symlinked review dir: $PWD/review" >&2; exit 1; }
for out in review/strip.jpg review/compare.jpg; do
  [ ! -L "$out" ] || { echo "refusing symlinked output path: $PWD/$out" >&2; exit 1; }
done
[ -f "$IN" ] || { echo "input is not a regular file: $IN" >&2; exit 2; }
[ -z "${A[1]:-}" ] || [ -f "${A[1]}" ] || { echo "reference is not a regular file: ${A[1]}" >&2; exit 2; }
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
bash "$K/filmkit/review/strip.sh" "$IN" 0 "$D" 4 review/strip.jpg
[ -z "${A[1]:-}" ] || PYTHONPATH="$K" python3 -m filmkit.review.strip "${A[1]}" "$IN" review/compare.jpg
