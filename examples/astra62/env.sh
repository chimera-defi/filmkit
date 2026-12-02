export FILMKIT_HOME=${FILMKIT_HOME:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}
export PYTHONPATH=$FILMKIT_HOME
export PYTHONDONTWRITEBYTECODE=1
export PW=${PW:-$("$FILMKIT_HOME/bin/filmkit" pw)}
