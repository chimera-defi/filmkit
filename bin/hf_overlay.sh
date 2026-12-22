#!/usr/bin/env bash
# Lay a transparent HyperFrames overlay (render --format mov|webm) over a FilmKit mp4, keeping the base audio.
# usage: bin/hf_overlay.sh BASE.mp4 OVERLAY.mov|webm OUT.mp4 [START_SECONDS]
set -euo pipefail
base=$1 ov=$2 out=$3 t=${4:-0}
dec=()
# webm alpha only survives the libvpx-vp9 decoder; ffmpeg's native vp9 drops it
[[ $ov == *.webm ]] && dec=(-c:v libvpx-vp9)
b=${out##*/}; case $b in *.*) ext=.${b##*.};; *) ext=;; esac
TMP=$(mktemp "${out}.tmp.XXXXXX$ext")
trap 'rm -f "$TMP"' EXIT
chmod "$(printf '%o' $(( 0666 & ~8#$(umask) )))" "$TMP"
ffmpeg -v error -y -i "$base" "${dec[@]}" -itsoffset "$t" -i "$ov" \
  -filter_complex "[0:v][1:v]overlay=eof_action=pass:format=auto,format=yuv420p[v]" \
  -map "[v]" -map "0:a?" -c:v libx264 -crf 16 -c:a copy -shortest "$TMP"
mv -f "$TMP" "$out"
trap - EXIT
w=$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 "$out")
echo "wrote $out ($w)"
