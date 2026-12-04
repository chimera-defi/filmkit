#!/bin/sh
# v98 = v97 with the last live-action beat (53.96-56.96 s) replaced by the new lantern-on-water take.
# Run from a folder holding lantern_thief_v97.mp4 and art/w1v.mp4 (made by shots/W/gen_W.py). Audio is copied unchanged.
set -e
ffmpeg -v error -y -ss 0.5 -t 3.0 -i art/w1v.mp4 -an -vf "scale=1080:1350:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1350,fps=24,setsar=1" -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p L4w.mp4
ffmpeg -v error -y -i lantern_thief_v97.mp4 -i L4w.mp4 -filter_complex "[0:v]trim=0:53.958333,setpts=PTS-STARTPTS[a];[0:v]trim=56.958333,setpts=PTS-STARTPTS[c];[a][1:v][c]concat=n=3:v=1:a=0[v]" -map "[v]" -map 0:a -c:v libx264 -preset slow -crf 22 -maxrate 2.2M -bufsize 4M -pix_fmt yuv420p -r 24 -c:a copy -movflags +faststart lantern_thief_v98.mp4
