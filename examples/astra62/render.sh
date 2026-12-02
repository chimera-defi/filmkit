#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
python3 -m filmkit.timeline timeline.json
python3 render.py
