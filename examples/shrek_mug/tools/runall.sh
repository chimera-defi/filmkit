#!/bin/bash
# 12 parallel render workers write PNG frames to $F; mux with ffmpeg afterwards (see ../README.md)
F=${F:-frames}; mkdir -p "$F"
n=${N:-1349}; k=12; per=$(( (n+k-1)/k ))
for i in $(seq 0 $((k-1))); do a=$((i*per)); b=$((a+per)); [ $b -gt $n ] && b=$n; python3 tools/render.py $a $b "$F" & done
wait; echo DONE
