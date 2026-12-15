#!/usr/bin/env bash
# PART=1 SCALE=0.4444 OUT=... bash build.sh   (omit SCALE for full resolution)
set -euo pipefail
cd "$(dirname "$0")"
KIT=$(cd ../.. && pwd)
export PYTHONPATH="$KIT" PYTHONDONTWRITEBYTECODE=1
PART=${PART:-1}
SCALE=${SCALE:-1}
OUT=${OUT:-out/shadows_final.mp4}
RAW=${RAW:-p$PART/raw.mp4}
python3 verify_math.py
python3 make.py --part "$PART"
mkdir -p "$(dirname "$OUT")" "$(dirname "$RAW")"
python3 audio/make.py "p$PART/schedule.json" "p$PART/sound_raw$PART.wav"
ffmpeg -y -loglevel error -i p$PART/sound_raw$PART.wav -af "acompressor=threshold=-26dB:ratio=4:attack=3:release=120:makeup=6,alimiter=limit=0.5:level=0" p$PART/sound$PART.wav
LN="I=-16:TP=-1.5:LRA=7"
M=$(ffmpeg -hide_banner -nostats -i p$PART/sound$PART.wav -af "loudnorm=$LN:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
mj() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=$LN:measured_I=$(mj input_i):measured_TP=$(mj input_tp):measured_LRA=$(mj input_lra):measured_thresh=$(mj input_thresh):offset=$(mj target_offset):linear=true,aresample=48000"
if [[ -z "${SKIP_RENDER:-}" ]]; then
  bash "$KIT/filmkit/canvas/render.sh" "p$PART" "$RAW" "${JOBS:-6}" "$SCALE" \
    --x264 "-crf 16 -preset fast -maxrate 26M -bufsize 52M" --q .98
fi
ffmpeg -y -loglevel error -i "$RAW" -i "p$PART/sound$PART.wav" -filter_complex "[1:a]${AF}[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames -of compact "$OUT"
