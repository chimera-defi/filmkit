#!/usr/bin/env bash
# build.sh [16x9|9x16|both]: layout -> render + final encode in one pass (FilmKit canvas work pool) -> sound (numpy) -> mux + loudnorm -> out/tools_v2*.mp4
# needs: uv (runs make.py and audio/make.py with numpy and pillow), bun or node (the render driver), ffmpeg, Playwright ($PW, or found by `python3 -m filmkit pw`); KEYED=dir of the 29 keyed mug PNGs on first run
set -euo pipefail
cd "$(dirname "$0")"; KIT=$(cd ../.. && pwd); mkdir -p out
export PYTHONPATH=$KIT
[ -d assets/mugs ] && [ "$(ls assets/mugs | wc -l)" -ge 29 ] || uv run --quiet --script make.py --src "${KEYED:?set KEYED to the keyed mug PNG folder}"
uv run --quiet --script make.py >/dev/null
JOBS=${JOBS:-$(nproc)}
X264="-crf 19 -maxrate 14M -bufsize 28M -preset medium"   # one encode, straight from the frames (was crf 16 fast, then crf 19 slow)
sound() { # the schedule is the same in both ratios: one soundtrack
  uv run --quiet --script audio/make.py "$1/schedule.json" out/sound_raw.wav
  ffmpeg -y -loglevel error -i out/sound_raw.wav -af "acompressor=threshold=-26dB:ratio=4:attack=3:release=120:makeup=6,alimiter=limit=0.5:level=0" out/sound.wav
  LN="I=-16:TP=-1.5:LRA=7"
  M=$(ffmpeg -hide_banner -nostats -i out/sound.wav -af "loudnorm=$LN:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
  mj() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
  AF="loudnorm=$LN:measured_I=$(mj input_i):measured_TP=$(mj input_tp):measured_LRA=$(mj input_lra):measured_thresh=$(mj input_thresh):offset=$(mj target_offset):linear=true,aresample=48000"
}
finish() { # $1 = v169|v916, $2 = output name
  [ "$1" = "${SKIP_RENDER:-}" ] || bash "$KIT/filmkit/canvas/render.sh" "$1" "out/raw_$1.mp4" "$JOBS" 1 --x264 "$X264" --grade "noise=alls=3:allf=t"
  ffmpeg -y -loglevel error -i "out/raw_$1.mp4" -i out/sound.wav -filter_complex "[1:a]${AF}[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "out/$2"
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -of compact "out/$2"
}
case "${1:-both}" in
  16x9) sound v169; finish v169 tools_v2.mp4;;
  9x16) sound v916; finish v916 tools_v2_9x16.mp4;;
  both) sound v169; finish v169 tools_v2.mp4; finish v916 tools_v2_9x16.mp4;;
esac
