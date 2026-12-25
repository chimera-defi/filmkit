#!/bin/bash
# Run from this composition directory with an empty output directory.
set -eu
out=$(realpath "$1")
node "$HOME/.agents/skills/hyperframes/scripts/plugin-cli.mjs" render --fps 30 --workers 4 --crf 13 --strict -o "$out/silent.mp4"
python3 score.py schedule.json "$out/score.wav"
ffmpeg -v error -i "$out/silent.mp4" -i "$out/score.wav" -map 0:v -map 1:a -af "acompressor=threshold=-26dB:ratio=4:attack=3:release=120:makeup=6,alimiter=limit=0.5:level=0,loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000" -c:a pcm_s16le -c:v copy "$out/master.mkv"
cp release.sh "$out/"
cd "$out"
bash release.sh
