import sys, pathlib, os, stat, numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from filmkit.safeio import atomic_replace
if len(sys.argv) != 4:
    raise SystemExit("usage: montage.py DIR IDX1,IDX2 OUT.png")
d=sys.argv[1]
try: idx=[int(i) for i in sys.argv[2].split(',')]
except ValueError: raise SystemExit("montage: indices must be comma-separated integers")
if not idx or any(i < 0 for i in idx):
    raise SystemExit("montage: indices must be non-negative integers")
if not pathlib.Path(d).is_dir():
    raise SystemExit(f"montage: not a directory: {d}")
ims=[]
for i in idx:
    p = pathlib.Path(d) / f"b_{i:03d}.png"
    try: st = os.lstat(p)
    except OSError: raise SystemExit(f"montage: missing frame: {p}")
    if not stat.S_ISREG(st.st_mode):
        raise SystemExit(f"montage: frame is not a regular file: {p}")
    with Image.open(p) as im:
        a=np.array(im).astype(np.float32); v=(a[...,0]*256+a[...,1])/65535
        ims.append(Image.fromarray((v*255).astype(np.uint8)).resize((180,225)))
o=Image.new('L',(180*len(ims),225)); [o.paste(m,(k*180,0)) for k,m in enumerate(ims)]
with atomic_replace(sys.argv[3]) as tmp: o.save(tmp)
