#!/usr/bin/env bash
# reviewers.sh N prompt.txt [outdir=.]
# Run the same prompt past independent read-only reviewers (env FILMKIT_REVIEWERS, default "opus sonnet haiku") in the background.
# Writes r<N>_<model>.txt (answer), .err, r<N>_pids.txt (one "model pid" line each).
# Check with: reviewers.sh N --done [outdir]. Kill by recorded PID only, never by pattern.
# Flags checked live: a haiku call with these flags read an image outside the working directory and printed VERDICT.
set -euo pipefail
set -f
N=${1:?round number}; P=${2:?prompt file}; D=${3:-.}
MODELS=${FILMKIT_REVIEWERS:-"opus sonnet haiku"}
case "$N" in ''|.*|*[!A-Za-z0-9_-]*) echo "reviewers: bad round number: $N" >&2; exit 2;; esac
while :; do DD=${D%/}; DD=${DD%/.}; [ -n "$DD" ] && [ "$DD" != "$D" ] || break; D=$DD; done
if [ -L "$D" ]; then echo "reviewers: refusing a symlinked outdir: $D" >&2; exit 2; fi
for m in $MODELS; do
  case "$m" in ''|.*|*[!A-Za-z0-9._:@-]*) echo "reviewers: bad model name: $m" >&2; exit 2;; esac
done
if [ "$P" = "--done" ]; then
  for m in $MODELS; do
    f="$D/r${N}_$m.txt"; p="$D/r${N}_pids.txt"; pid=
    if [ -f "$p" ] && [ ! -L "$p" ]; then pid=$(awk -v m=$m '$1==m{print $2}' "$p"); fi
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then echo "$m running (pid $pid)"
    elif [ -f "$f" ] && [ ! -L "$f" ] && grep -q '^VERDICT' "$f" 2>/dev/null; then echo "$m done: $(grep '^VERDICT' "$f")"
    else echo "$m ended without a VERDICT, see $D/r${N}_$m.err"; fi
  done; exit 0
fi
pids="$D/r${N}_pids.txt"
prep() { local f=$1; if [ -L "$f" ] || { [ -e "$f" ] && { [ ! -f "$f" ] || [ "$(stat -c %h "$f")" -gt 1 ]; }; }; then rm -f -- "$f"; fi; }
prep "$pids"
for m in $MODELS; do prep "$D/r${N}_$m.txt"; prep "$D/r${N}_$m.err"; done
: > "$pids"
for m in $MODELS; do
  # Read is the only tool: reviewers cannot run commands or edit anything.
  nohup claude -p --model "$m" --tools Read --allowedTools Read --permission-mode dontAsk \
    < "$P" > "$D/r${N}_$m.txt" 2> "$D/r${N}_$m.err" &
  echo "$m $!" >> "$pids"
done
echo "launched round $N: $(tr '\n' ' ' < "$pids")"
echo "check: $0 $N --done $D"
