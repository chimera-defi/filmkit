#!/usr/bin/env bash
# build.sh [16x9|9x16|both]: layout -> render (FilmKit canvas) -> sound (numpy) -> FFmpeg finish -> out/tools_v2*.mp4
# needs: node, ffmpeg, python3 + numpy + PIL, Playwright (found by `python3 -m filmkit pw`); KEYED=dir of the 29 keyed mug PNGs on first run
set -euo pipefail
cd "$(dirname "$0")"; KIT=$(cd ../.. && pwd); mkdir -p out
export PYTHONPATH=$KIT; [ -d assets/mugs ] && [ "$(ls assets/mugs | wc -l)" -ge 29 ] || python3 make.py --src "${KEYED:?set KEYED to the keyed mug PNG folder}"
python3 make.py >/dev/null
JOBS=${JOBS:-10}
finish() { # $1 = v169|v916, $2 = output name
  [ "$1" = "${SKIP_RENDER:-}" ] || bash "$KIT/filmkit/canvas/render.sh" "$1" "out/raw_$1.mp4" "$JOBS"
  python3 audio/make.py "$1/schedule.json" out/sound_raw.wav
  ffmpeg -y -loglevel error -i out/sound_raw.wav -af "acompressor=threshold=-26dB:ratio=4:attack=3:release=120:makeup=6,alimiter=limit=0.5:level=0" out/sound.wav
  LN="I=-16:TP=-1.5:LRA=7"
  M=$(ffmpeg -hide_banner -nostats -i out/sound.wav -af "loudnorm=$LN:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
  mj() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
  AF="loudnorm=$LN:measured_I=$(mj input_i):measured_TP=$(mj input_tp):measured_LRA=$(mj input_lra):measured_thresh=$(mj input_thresh):offset=$(mj target_offset):linear=true,aresample=48000"
  ffmpeg -y -loglevel error -i "out/raw_$1.mp4" -i out/sound.wav -filter_complex "[0:v]noise=alls=3:allf=t,format=yuv420p[v];[1:a]$AF[a]" \
    -map "[v]" -map "[a]" -c:v libx264 -crf 19 -maxrate 14M -bufsize 28M -preset slow -c:a aac -b:a 192k -movflags +faststart -shortest "out/$2"
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -of compact "out/$2"
}
case "${1:-both}" in 16x9) finish v169 tools_v2.mp4;; 9x16) finish v916 tools_v2_9x16.mp4;; both) finish v169 tools_v2.mp4; finish v916 tools_v2_9x16.mp4;; esac
