#!/usr/bin/env bash
# reviewers.sh N prompt.txt [outdir=.]
# Run the same prompt past independent read-only reviewers (env FILMKIT_REVIEWERS, default "opus sonnet haiku") in the background.
# Writes r<N>_<model>.txt (answer), .err, r<N>_pids.txt (one "model pid" line each).
# Check with: reviewers.sh N --done [outdir]. Kill by recorded PID only, never by pattern.
# Flags checked live: a haiku call with these flags read an image outside the working directory and printed VERDICT.
set -euo pipefail
N=${1:?round number}; P=${2:?prompt file}; D=${3:-.}
MODELS=${FILMKIT_REVIEWERS:-"opus sonnet haiku"}
if [ "$P" = "--done" ]; then
  for m in $MODELS; do
    f="$D/r${N}_$m.txt"; pid=$(awk -v m=$m '$1==m{print $2}' "$D/r${N}_pids.txt")
    if kill -0 "$pid" 2>/dev/null; then echo "$m running (pid $pid)"
    elif grep -q '^VERDICT' "$f" 2>/dev/null; then echo "$m done: $(grep '^VERDICT' "$f")"
    else echo "$m ended without a VERDICT, see $D/r${N}_$m.err"; fi
  done; exit 0
fi
: > "$D/r${N}_pids.txt"
for m in $MODELS; do
  # Read is the only tool: reviewers cannot run commands or edit anything.
  nohup claude -p --model "$m" --tools Read --allowedTools Read --permission-mode dontAsk \
    < "$P" > "$D/r${N}_$m.txt" 2> "$D/r${N}_$m.err" &
  echo "$m $!" >> "$D/r${N}_pids.txt"
done
echo "launched round $N: $(tr '\n' ' ' < "$D/r${N}_pids.txt")"
echo "check: $0 $N --done $D"
