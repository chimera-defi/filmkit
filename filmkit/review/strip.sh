#!/usr/bin/env bash
# strip.sh in.mp4 t0 t1 fps out.jpg [cols=6] [w=480]
# Contact strip of [t0,t1] sampled at fps, timestamp burned into every frame.
set -euo pipefail
[ $# -ge 5 ] && [ $# -le 7 ] || { sed -n 2,3p "$0"; exit 2; }
IN=$1; T0=$2; T1=$3; FPS=$4; OUT=$5; COLS=${6:-6}; W=${7:-480}
for p in "$IN" "$OUT"; do case $p in ''|-*) echo "$0: invalid path: $p" >&2; exit 2;; esac; done
num() { [[ $1 =~ ^[0-9]+([.][0-9]+)?$ ]]; }
posint() { [[ $1 =~ ^[1-9][0-9]*$ ]]; }
num "$T0" && num "$T1" && num "$FPS" && posint "$COLS" && posint "$W" \
  || { echo "$0: T0/T1/FPS must be non-negative numbers and COLS/W positive integers" >&2; exit 2; }
awk -v a="$T0" -v b="$T1" -v f="$FPS" 'BEGIN{exit !(b >= a && f > 0)}' \
  || { echo "$0: need T1 >= T0 and FPS > 0" >&2; exit 2; }
N=$(awk -v a="$T0" -v b="$T1" -v f="$FPS" 'BEGIN{n=int((b-a)*f+0.5); if(n<1)n=1; print n}')
ROWS=$(( (N + COLS - 1) / COLS ))
DUR=$(awk -v a="$T0" -v b="$T1" 'BEGIN{printf "%.9f", b-a}')
b=${OUT##*/}; case $b in *.*) ext=.${b##*.};; *) ext=;; esac
if [[ -f "$OUT" && ! -L "$OUT" ]]; then
  MODE=$(stat -c '%a' -- "$OUT")
else
  MODE=$(printf '%o' $(( 0666 & ~8#$(umask) )))
fi
TMP=$(mktemp -- "${OUT}.tmp.XXXXXX$ext")
trap 'rm -f "$TMP"' EXIT
ffmpeg -nostdin -y -loglevel error -ss "$T0" -t "$DUR" -i "$IN" \
 -vf "fps=$FPS,scale=$W:-2,drawtext=text='%{pts\:hms\:$T0}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,tile=${COLS}x${ROWS}" \
 -frames:v 1 -q:v 4 "$TMP"
chmod "$MODE" "$TMP"
mv -f -- "$TMP" "$OUT"
trap - EXIT
