#!/usr/bin/env bash
# build.sh: layout -> render (FilmKit canvas work pool) -> sound (numpy) -> mux + two-pass loudnorm -> ${OUT:-out/part$PART.mp4} (1080x1350, 30 fps, part $PART)
# needs: uv (make.py and audio/make.py with numpy), bun or node, ffmpeg, Playwright ($PW, or found by `python3 -m filmkit pw`)
set -euo pipefail
PART=${PART:-1}
cd "$(dirname "$0")"; KIT=$(cd ../.. && pwd); mkdir -p out
export PYTHONPATH=$KIT
uv run --quiet --script make.py --part $PART >/dev/null
JOBS=${JOBS:-$(nproc)}
X264="-crf 19 -maxrate 14M -bufsize 28M -preset medium"
uv run --quiet --script audio/make.py p$PART/schedule.json out/sound_raw$PART.wav
ffmpeg -y -loglevel error -i out/sound_raw$PART.wav -af "acompressor=threshold=-26dB:ratio=4:attack=3:release=120:makeup=6,alimiter=limit=0.5:level=0" out/sound$PART.wav
LN="I=-16:TP=-1.5:LRA=7"
M=$(ffmpeg -hide_banner -nostats -i out/sound$PART.wav -af "loudnorm=$LN:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
mj() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=$LN:measured_I=$(mj input_i):measured_TP=$(mj input_tp):measured_LRA=$(mj input_lra):measured_thresh=$(mj input_thresh):offset=$(mj target_offset):linear=true,aresample=48000"
[ -n "${SKIP_RENDER:-}" ] || bash "$KIT/filmkit/canvas/render.sh" p$PART ${RAW:-out/raw$PART.mp4} "$JOBS" ${SCALE:-1} --x264 "$X264" --grade "noise=alls=3:allf=t"
ffmpeg -y -loglevel error -i ${RAW:-out/raw$PART.mp4} -i out/sound$PART.wav -filter_complex "[1:a]${AF}[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest ${OUT:-out/part$PART.mp4}
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -of compact ${OUT:-out/part$PART.mp4}
