#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out
python3 audio/score.py
python3 - <<'PY'
import json,re,subprocess
from pathlib import Path
base=['ffmpeg','-hide_banner','-nostats','-i','out/premix.wav']
target='loudnorm=I=-16:LRA=10:TP=-1.5'
measure=subprocess.run(base+['-af',target+':print_format=json','-f','null','-'],capture_output=True,check=True)
m=json.loads(re.findall(r'\{[^{}]+\}',measure.stderr.decode())[-1])
af=target+':linear=true'+''.join(':'+k+'='+m[v] for k,v in [('measured_I','input_i'),('measured_LRA','input_lra'),('measured_TP','input_tp'),('measured_thresh','input_thresh'),('offset','target_offset')])
subprocess.run(base+['-loglevel','error','-y','-af',af,'-ar','48000','-c:a','pcm_s24le','out/track.wav'],check=True)
PY
