#!/usr/bin/env bash
# build.sh [draft|final] [--photos DIR] [--work OUTDIR] [--style anime|none]
# painted mode (no --photos): schedule + render + sound + mux -> out/sealdrop_journey_<mode>.mp4 (draft = 480p, final = 1080x1350)
# photo mode: builds a photo film from DIR (folder or .zip of jpg/jpeg/png/heic/webp); all derived files go under --work
# needs: uv, bun or node, ffmpeg, Playwright ($PW, or found by `python3 -m filmkit pw`). Source art is read from the journey kit (read-only; see make.py).
set -euo pipefail
ORIG=$(pwd); HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE"; KIT=$(cd ../.. && pwd); export PYTHONPATH=$KIT
MODE=draft; PHOTOS=""; WORK=""; STYLE=anime
while [ $# -gt 0 ]; do
  case "$1" in
    draft|final) MODE=$1; shift ;;
    --photos) PHOTOS=${2:?--photos needs a path}; shift 2 ;;
    --work) WORK=${2:?--work needs a path}; shift 2 ;;
    --style) STYLE=${2:?--style needs anime|none}; shift 2 ;;
    *) echo "build.sh: unknown argument: $1" >&2; exit 2 ;;
  esac
done
SC=1; [ "$MODE" = draft ] && SC=0.4444445
if [ -n "$PHOTOS" ]; then
  PHOTOS=$(python3 -c 'import os,sys; print(os.path.abspath(os.path.join(sys.argv[1], sys.argv[2])))' "$ORIG" "$PHOTOS")
  if [ -z "$WORK" ]; then
    WORK=$(python3 -c 'import os,sys; src,kit=sys.argv[1],sys.argv[2]
base=os.path.dirname(src) if os.path.isdir(src) else os.path.dirname(os.path.abspath(src))
stem=os.path.basename(src) if os.path.isdir(src) else os.path.splitext(os.path.basename(src))[0]
w=os.path.abspath(os.path.join(base, stem+"_work"))
if w==kit or w.startswith(kit+os.sep): w=os.path.join("/tmp", "sealdrop_journey_"+stem+"_work")
print(w)' "$PHOTOS" "$KIT")
  else
    WORK=$(python3 -c 'import os,sys; print(os.path.abspath(os.path.join(sys.argv[1], sys.argv[2])))' "$ORIG" "$WORK")
  fi
  mkdir -p "$WORK/out"
  uv run --quiet --script make.py --photos "$PHOTOS" --work "$WORK" --style "$STYLE"
  uv run --quiet --script audio/make.py "$WORK/schedule.json" "$WORK/out/sound_raw.wav"
  ffmpeg -y -loglevel error -i "$WORK/out/sound_raw.wav" -af "acompressor=threshold=-24dB:ratio=4:attack=3:release=120:makeup=5,alimiter=limit=0.85,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000" "$WORK/out/sound.wav"
  bash "$KIT/filmkit/canvas/render.sh" "$WORK" "$WORK/out/raw_$MODE.mp4" "${JOBS:-$(nproc)}" "$SC" --x264 "-crf 19 -preset medium" --grade "noise=alls=2:allf=t"
  ffmpeg -y -loglevel error -i "$WORK/out/raw_$MODE.mp4" -i "$WORK/out/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "$WORK/out/sealdrop_journey_$MODE.mp4"
  ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact "$WORK/out/sealdrop_journey_$MODE.mp4"
  exit 0
fi
mkdir -p out
uv run --quiet --script make.py >/dev/null
uv run --quiet --script audio/make.py schedule.json out/sound_raw.wav
ffmpeg -y -loglevel error -i out/sound_raw.wav -af "acompressor=threshold=-24dB:ratio=4:attack=3:release=120:makeup=5,alimiter=limit=0.85,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000" out/sound.wav
bash "$KIT/filmkit/canvas/render.sh" . "out/raw_$MODE.mp4" "${JOBS:-$(nproc)}" "$SC" --x264 "-crf 19 -preset medium" --grade "noise=alls=2:allf=t"
ffmpeg -y -loglevel error -i "out/raw_$MODE.mp4" -i out/sound.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "out/sealdrop_journey_$MODE.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact "out/sealdrop_journey_$MODE.mp4"
