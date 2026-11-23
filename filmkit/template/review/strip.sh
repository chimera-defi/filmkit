#!/usr/bin/env bash
# strip.sh [film.mp4] [ref.mp4]: 4 fps timestamped strip -> review/strip.jpg; with a ref also review/compare.jpg.
# Paths are relative to where you run it; no film.mp4 -> out/film.mp4 of this film.
set -e; A=(); for p in "$@"; do [ "${p#/}" != "$p" ] || p=$PWD/$p; A+=("$p"); done
cd "$(dirname "$0")/.."; IN=${A[0]:-out/film.mp4}
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
bash "${FILMKIT:-__KIT__}/filmkit/review/strip.sh" "$IN" 0 "$D" 4 review/strip.jpg
[ -z "${A[1]:-}" ] || PYTHONPATH="${FILMKIT:-__KIT__}" python3 -m filmkit.review.strip "${A[1]}" "$IN" review/compare.jpg
