#!/usr/bin/env bash
# cue-locked track from audio/events.json -> out/track.wav; mux with <kit>/filmkit/cut/finish.sh
K=${FILMKIT_HOME:-$(python3 -c 'import filmkit,pathlib;print(pathlib.Path(filmkit.__file__).resolve().parents[1])' 2>/dev/null)}
[ -n "$K" ] || { echo "set FILMKIT_HOME to your film-kit checkout or run via \`python3 -m filmkit make\`"; exit 1; }
set -e; cd "$(dirname "$0")/.."
PYTHONPATH="$K" python3 -m filmkit.cut.audio timeline.json audio/events.json out/track.wav
