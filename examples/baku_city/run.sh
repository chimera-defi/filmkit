#!/usr/bin/env bash
set -eo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

export PATH="$HOME/.local/bin:$PATH"
export BAKU_RUNTIME_DIR="${BAKU_RUNTIME_DIR:-/tmp/baku}"
export BAKU_GPU="${BAKU_GPU:-0}"
BA_SESSION="${BAKU_SESSION:-baku-city}"

SUDO=""
if [ "$(id -u)" -ne 0 ]; then
  SUDO="sudo"
fi

need_apt=0
for tool in zstd blender ffmpeg; do
  command -v "$tool" >/dev/null 2>&1 || need_apt=1
done
if [ "$need_apt" -eq 1 ]; then
  $SUDO apt-get update
  $SUDO apt-get install -y zstd blender ffmpeg
fi

if ! command -v ba >/dev/null 2>&1; then
  curl -fsSL https://anoma.ly/release/baku/cli/stable/install | sh
fi

mkdir -p frames out
ba --session "$BA_SESSION" script city.js --root "$HERE" --params "{\"out_dir\":\"$HERE/frames\"}"
ffmpeg -y -framerate 24 -start_number 1 -i "$HERE/frames/frame_%04d.png" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart "$HERE/out/city.mp4"
ba --session "$BA_SESSION" session.shutdown >/dev/null 2>&1 || true
