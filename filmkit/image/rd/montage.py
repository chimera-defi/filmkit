import sys, pathlib, numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from filmkit.safeio import atomic_replace
d=sys.argv[1]; idx=[int(i) for i in sys.argv[2].split(',')]; ims=[]
for i in idx:
    a=np.array(Image.open(f"{d}/b_{i:03d}.png")).astype(np.float32); v=(a[...,0]*256+a[...,1])/65535
    ims.append(Image.fromarray((v*255).astype(np.uint8)).resize((180,225)))
o=Image.new('L',(180*len(ims),225)); [o.paste(m,(k*180,0)) for k,m in enumerate(ims)]
with atomic_replace(sys.argv[3]) as tmp: o.save(tmp)
