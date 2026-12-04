import sys, numpy as np
from PIL import Image
d=sys.argv[1]; idx=[int(i) for i in sys.argv[2].split(',')]; ims=[]
for i in idx:
    a=np.array(Image.open(f"{d}/b_{i:03d}.png")).astype(np.float32); v=(a[...,0]*256+a[...,1])/65535
    ims.append(Image.fromarray((v*255).astype(np.uint8)).resize((180,225)))
o=Image.new('L',(180*len(ims),225)); [o.paste(m,(k*180,0)) for k,m in enumerate(ims)]; o.save(sys.argv[3])
