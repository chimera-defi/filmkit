#!/usr/bin/env bash
# build.sh: verify math -> layout -> render (FilmKit canvas work pool) -> sound (numpy) -> mux + two-pass -16 LUFS loudnorm
# Default output: out/ch_szpiro_720.mp4 (720x900, 30 fps, 55 s, -16 LUFS)
set -euo pipefail
cd "$(dirname "$0")"
KIT=$(cd ../../.. && pwd)
mkdir -p out
export PYTHONPATH=$KIT

python3 verify_math.py
python3 make.py "$@"

JOBS=${JOBS:-$(nproc)}
SCALE=${SCALE:-0.6666667}
OUT=${OUT:-out/ch_szpiro_720.mp4}
RAW=${RAW:-out/raw_720.mp4}
X264="-crf 19 -maxrate 14M -bufsize 28M -preset medium"

uv run --quiet --script audio/make.py build/schedule.json out/sound_raw.wav
ffmpeg -y -loglevel error -i out/sound_raw.wav \
  -af "acompressor=threshold=-26dB:ratio=4:attack=3:release=120:makeup=6,alimiter=limit=0.5:level=0" \
  out/sound.wav

LN="I=-16:TP=-1.5:LRA=7"
M=$(ffmpeg -hide_banner -nostats -i out/sound.wav -af "loudnorm=$LN:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
mj() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=$LN:measured_I=$(mj input_i):measured_TP=$(mj input_tp):measured_LRA=$(mj input_lra):measured_thresh=$(mj input_thresh):offset=$(mj target_offset):linear=true,aresample=48000"

[ -n "${SKIP_RENDER:-}" ] || bash "$KIT/filmkit/canvas/render.sh" build "$RAW" "$JOBS" "$SCALE" --x264 "$X264" --grade "noise=alls=3:allf=t"

ffmpeg -y -loglevel error -i "$RAW" -i out/sound.wav -filter_complex "[1:a]${AF}[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"

ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,r_frame_rate,duration -of compact "$OUT"
