#!/bin/bash
cd .; export PYTHONPATH=${KIT:-../..}
python3 - "$@" <<'PY'
import sys,subprocess,concurrent.futures as cf,os
sys.path.insert(0,'tools'); from styles import S,BASE
sel=sys.argv[1:] 
jobs=[(i+1,s) for i,s in enumerate(S) if (not sel or s[0] in sel) and not os.path.exists(f"art/st_{i+1:02d}_{s[0]}.png")]
def run(j):
    i,(slug,name,p)=j
    r=subprocess.run(["python3","-m","filmkit","image","edit","art/mug_1.png",BASE+p,f"art/st_{i:02d}_{slug}.png"],capture_output=True,text=True)
    return slug,r.returncode,r.stderr[-200:]
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(run,jobs): print(r,flush=True)
PY
