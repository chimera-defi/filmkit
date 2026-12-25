set -eu
mkdir -p site/research/shadows
out=$PWD/site/research/shadows
export OMP_NUM_THREADS=2
for enc in h264 vp9; do
 for w in 720 1080; do
  if [ "$w" = 720 ]; then rate=1360k; else rate=2150k; fi
    if [ "$enc" = h264 ]; then
      opts="-c:v libx264 -preset medium -profile:v high -pix_fmt yuv420p -g 90 -threads 8"
      audio="-c:a aac -b:a 112k -movflags +faststart"
      ext=mp4
    else
      opts="-c:v libvpx-vp9 -cpu-used 5 -row-mt 1 -tile-columns 2 -threads 8 -g 90 -pix_fmt yuv420p"
      audio="-c:a libopus -b:a 96k"
      ext=webm
    fi
    echo "$(date -u) $enc $w"
    ffmpeg -y -v error -i master.mkv -vf scale=$w:-2:flags=lanczos $opts -b:v $rate -passlogfile "$enc-$w" -pass 1 -an -f null /dev/null
    ffmpeg -y -v error -i master.mkv -vf scale=$w:-2:flags=lanczos $opts -b:v $rate -passlogfile "$enc-$w" -pass 2 $audio "$out/shadows-$w.$ext"
    stat -c '%s %n' "$out/shadows-$w.$ext"
  done
done
