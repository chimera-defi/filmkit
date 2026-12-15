#!/usr/bin/env bash
# build.sh -- render proj/ (HyperFrames), make the sound in code, finish with FFmpeg -> out/tools16.mp4
# needs: node, ffmpeg, python3+numpy, the HyperFrames skill launcher (HF_CLI, default ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs)
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p out
HF_CLI=${HF_CLI:-$HOME/.claude/skills/hyperframes/scripts/plugin-cli.mjs}
(cd proj && node "$HF_CLI" render --quality delivery --output ../out/raw.mp4)
# landing times come from scene.js (the SHOTS table), so sound and picture cannot drift
node --input-type=module -e '
import { readFileSync } from "node:fs";
const src = readFileSync("proj/scene.js", "utf8").replace(/^import .*$/m, "").split("\nconst W")[0].replace("export ", "");
const SHOTS = new Function(src + "; return SHOTS;")();
const t = SHOTS.map(s => s.landing);
console.log(JSON.stringify({ peels: t, lands: t, pull: 20.9, line: 24.4, dur: 33 }));' > out/landings.json
python3 audio/make.py out/landings.json out/sound.wav
# finish: gentle vignette, fine grain (about 2.5 %), two-pass loudnorm to -16 LUFS, AAC 192k, no bloom or glow
LN="I=-16:TP=-1.5:LRA=7"
M=$(ffmpeg -hide_banner -nostats -i out/sound.wav -af "loudnorm=$LN:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
mj() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=$LN:measured_I=$(mj input_i):measured_TP=$(mj input_tp):measured_LRA=$(mj input_lra):measured_thresh=$(mj input_thresh):offset=$(mj target_offset):linear=true,aresample=48000"
ffmpeg -y -loglevel error -i out/raw.mp4 -i out/sound.wav \
  -filter_complex "[0:v]vignette=angle=PI/16:mode=forward,noise=alls=3:allf=t,format=yuv420p[v];[1:a]${AF}[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 19 -maxrate 14M -bufsize 28M -preset slow -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k -movflags +faststart -shortest out/tools16.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -of compact out/tools16.mp4
