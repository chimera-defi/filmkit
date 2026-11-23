#!/usr/bin/env bash
# render.sh [out.mp4] [jobs=3] [scale=1]: parallel chunks, frame-count checked; out.mp4 is relative to where you run it
set -e; O=${1:-}; [ -z "$O" ] || [ "${O#/}" != "$O" ] || O=$PWD/$O
cd "$(dirname "$0")"
bash "${FILMKIT:-__KIT__}/filmkit/canvas/render.sh" . "${O:-out/film.mp4}" "${2:-3}" "${3:-1}"
