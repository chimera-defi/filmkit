#!/usr/bin/env bash
# strip.sh [film.mp4] [ref.mp4]: 4 fps timestamped strip -> review/strip.jpg; with a ref also review/compare.jpg
set -e; cd "$(dirname "$0")/.."; IN=${1:-out/film.mp4}
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
bash "__KIT__/filmkit/review/strip.sh" "$IN" 0 "$D" 4 review/strip.jpg
[ -z "${2:-}" ] || PYTHONPATH="__KIT__" python3 -m filmkit.review.strip "$2" "$IN" review/compare.jpg
