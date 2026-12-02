#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
bash "$FILMKIT_HOME/filmkit/cut/finish.sh" out/film.mp4 out/track.wav out/astra62.mp4 'format=yuv444p,eq=saturation=1.07:contrast=1.025:gamma=1.005'
python3 review/master.py
