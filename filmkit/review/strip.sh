#!/usr/bin/env bash
# strip.sh in.mp4 t0 t1 fps out.jpg [cols=6] [w=480]
# Contact strip of [t0,t1] sampled at fps, timestamp burned into every frame.
set -euo pipefail
[ $# -ge 5 ] || { sed -n 2,3p "$0"; exit 2; }
IN=$1; T0=$2; T1=$3; FPS=$4; OUT=$5; COLS=${6:-6}; W=${7:-480}
N=$(awk -v a="$T0" -v b="$T1" -v f="$FPS" 'BEGIN{n=int((b-a)*f+0.5); if(n<1)n=1; print n}')
ROWS=$(( (N + COLS - 1) / COLS ))
DUR=$(awk -v a="$T0" -v b="$T1" 'BEGIN{print b-a}')
b=${OUT##*/}; case $b in *.*) ext=.${b##*.};; *) ext=;; esac
TMP=$(mktemp "${OUT}.tmp.XXXXXX$ext")
trap 'rm -f "$TMP"' EXIT
chmod "$(printf '%o' $(( 0666 & ~8#$(umask) )))" "$TMP"
ffmpeg -nostdin -y -loglevel error -ss "$T0" -t "$DUR" -i "$IN" \
 -vf "fps=$FPS,scale=$W:-2,drawtext=text='%{pts\:hms\:$T0}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,tile=${COLS}x${ROWS}" \
 -frames:v 1 -q:v 4 "$TMP"
mv -f "$TMP" "$OUT"
trap - EXIT
