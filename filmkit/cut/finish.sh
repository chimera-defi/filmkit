#!/usr/bin/env bash
# filmkit/cut/finish.sh in.mp4 track.wav out.mp4 [grade] -- one pass film look (soft bloom, fine temporal grain, gentle vignette, colour grade) + AAC 192k; no wav -> silent. grade = ffmpeg colour filters, a look's "grade" in filmkit/styles/looks.json (default: the watercolour-anime one: slight warm lift, less saturated, a little darker)
set -euo pipefail
IN=$1; WAV=${2:-}; OUT=${3:?out.mp4}
for p in "$IN" "$OUT"; do case $p in ''|-*) echo "finish.sh: invalid path: $p" >&2; exit 2;; esac; done
case $WAV in -*) echo "finish.sh: invalid path: $WAV" >&2; exit 2;; esac
GRADE=${4:-colorbalance=rm=0.012:gm=0.004:bm=-0.012,format=yuv444p,eq=saturation=0.8:gamma=0.93:contrast=1.03}
[[ "$GRADE" =~ ^[A-Za-z0-9_.,:/*+=-]+$ ]] || { echo "finish.sh: unsafe grade filter" >&2; exit 2; }
IFS=',' read -r -a SEGS <<< "$GRADE"
for seg in "${SEGS[@]}"; do
  [[ "$seg" =~ ^[A-Za-z0-9_]+([=:][A-Za-z0-9_.,:/*+=-]*)?$ ]] || { echo "finish.sh: unsafe grade filter" >&2; exit 2; }
  case ${seg%%[=:]*} in
    scale|unsharp|format|fps|crop|pad|eq|hflip|vflip|transpose|hue|lut|colorbalance|noise|vignette|blend|split|gblur) ;;
    *) echo "finish.sh: unsafe grade filter" >&2; exit 2;;
  esac
done
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 -- "$IN"); H=${H%%,*}; SIG=$(awk -v h="$H" 'BEGIN{printf "%.1f", h*0.012}')
FC="[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.62/0 1/0.75',gblur=sigma=${SIG}[bl];[a][bl]blend=all_mode=screen:all_opacity=0.16[m];[m]$GRADE,format=gbrp,vignette=angle=PI/16:mode=forward,noise=alls=3:allf=t,scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
if [[ -f "$OUT" && ! -L "$OUT" ]]; then
  MODE=$(stat -c '%a' -- "$OUT")
else
  MODE=$(printf '%o' $(( 0666 & ~8#$(umask) )))
fi
b=${OUT##*/}; case $b in *.*) ext=.${b##*.};; *) ext=;; esac
TMP=$(mktemp -- "${OUT}.tmp.XXXXXX$ext")
trap 'rm -f -- "$TMP"' EXIT
if [[ -f "$WAV" ]]; then
  ffmpeg -nostdin -y -loglevel error -i "$IN" -i "$WAV" -filter_complex "$FC" -map "[v]" -map 1:a -af apad -c:v libx264 -crf 19 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -shortest "$TMP"
else
  echo "no wav ($WAV): writing silent video" >&2
  ffmpeg -nostdin -y -loglevel error -i "$IN" -filter_complex "$FC" -map "[v]" -c:v libx264 -crf 19 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv "$TMP"
fi
chmod -- "$MODE" "$TMP"
mv -fT -- "$TMP" "$OUT"
trap - EXIT
