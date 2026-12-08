#!/usr/bin/env bash
# build.sh [draft|final]: schedule + render + sound + mux -> out/sealdrop_journey_<mode>.mp4 (draft = 480p, final = 1080x1350)
# needs: uv, bun or node, ffmpeg, Playwright ($PW, or found by `python3 -m filmkit pw`). Source art is read from the journey kit (read-only; see make.py).
set -euo pipefail
cd "$(dirname "$0")"; KIT=$(cd ../.. && pwd); mkdir -p out; export PYTHONPATH=$KIT
MODE=${1:-draft}; SC=1; [ "$MODE" = draft ] && SC=0.4444445
uv run --quiet --script make.py >/dev/null
uv run --quiet --script audio/make.py schedule.json out/sound_raw.wav
ffmpeg -y -loglevel error -i out/sound_raw.wav -af "acompressor=threshold=-24dB:ratio=4:attack=3:release=120:makeup=5,alimiter=limit=0.85,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000" out/sound.wav
bash "$KIT/filmkit/canvas/render.sh" . "out/raw_$MODE.mp4" "${JOBS:-$(nproc)}" "$SC" --x264 "-crf 19 -preset medium" --grade "noise=alls=2:allf=t"
ffmpeg -y -loglevel error -i "out/raw_$MODE.mp4" -i out/sound.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "out/sealdrop_journey_$MODE.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact "out/sealdrop_journey_$MODE.mp4"
