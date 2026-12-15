# shellcheck shell=bash
export FILMKIT_HOME=${FILMKIT_HOME:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}
export PYTHONPATH=$FILMKIT_HOME
export PYTHONDONTWRITEBYTECODE=1
# Playwright is needed only for render.sh; finish.sh and audio run without it.
export PW=${PW:-$("$FILMKIT_HOME/bin/filmkit" pw 2>/dev/null || true)}
