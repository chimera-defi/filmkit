#!/usr/bin/env bash
# cue-locked track from audio/events.json -> out/track.wav; mux with filmkit/cut/finish.sh
set -e; cd "$(dirname "$0")/.."
PYTHONPATH="${FILMKIT:-../..}" python3 -m filmkit.cut.audio timeline.json audio/events.json out/track.wav
