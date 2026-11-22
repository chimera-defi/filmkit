#!/usr/bin/env bash
# render.sh [out.mp4] [jobs=3] [scale=1]: parallel chunks, frame-count checked
set -e; cd "$(dirname "$0")"
bash "__KIT__/filmkit/canvas/render.sh" . "${1:-out/film.mp4}" "${2:-3}" "${3:-1}"
