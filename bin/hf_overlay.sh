#!/usr/bin/env bash
# Lay a transparent HyperFrames overlay (render --format mov|webm) over a FilmKit mp4, keeping the base audio.
# usage: bin/hf_overlay.sh BASE.mp4 OVERLAY.mov|webm OUT.mp4 [START_SECONDS]
set -euo pipefail
[ $# -ge 3 ] && [ $# -le 4 ] || { echo "usage: $0 BASE.mp4 OVERLAY.mov|webm OUT.mp4 [START_SECONDS]" >&2; exit 2; }
base=$1 ov=$2 out=$3 t=${4:-0}
case $base in ''|-*) echo "$0: invalid base path: $base" >&2; exit 2;; esac
case $ov in ''|-*) echo "$0: invalid overlay path: $ov" >&2; exit 2;; esac
case $out in ''|-*) echo "$0: invalid output path: $out" >&2; exit 2;; esac
[[ ! -L "$out" && ! -d "$out" ]] || { echo "$0: invalid output path: $out" >&2; exit 2; }
[[ $t =~ ^-?([0-9]+([.][0-9]*)?|[.][0-9]+)$ ]] || { echo "$0: START_SECONDS must be a number: $t" >&2; exit 2; }
dec=()
# webm alpha only survives the libvpx-vp9 decoder; ffmpeg's native vp9 drops it
[[ $ov == *.webm ]] && dec=(-c:v libvpx-vp9)
if [[ -f "$out" && ! -L "$out" ]]; then
  MODE=$(stat -c '%a' -- "$out")
else
  MODE=$(printf '%o' $(( 0666 & ~8#$(umask) )))
fi
b=${out##*/}; case $b in *.*) ext=.${b##*.};; *) ext=;; esac
TMP=$(mktemp -- "${out}.tmp.XXXXXX$ext")
trap 'rm -f "$TMP"' EXIT
ffmpeg -v error -y -i "$base" "${dec[@]}" -itsoffset "$t" -i "$ov" \
  -filter_complex "[0:v][1:v]overlay=eof_action=pass:format=auto,format=yuv420p[v]" \
  -map "[v]" -map "0:a?" -c:v libx264 -crf 16 -c:a copy -shortest "$TMP"
chmod "$MODE" "$TMP"
mv -f -- "$TMP" "$out"
trap - EXIT
w=$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 -- "$out")
echo "wrote $out ($w)"
