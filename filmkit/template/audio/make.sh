#!/usr/bin/env bash
# cue-locked track from audio/events.json -> out/track.wav; mux with __KIT__/filmkit/cut/finish.sh
set -e; cd "$(dirname "$0")/.."
PYTHONPATH="${FILMKIT:-__KIT__}" python3 -m filmkit.cut.audio timeline.json audio/events.json out/track.wav
