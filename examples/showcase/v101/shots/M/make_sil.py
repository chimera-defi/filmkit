# Silhouette assets for shot M (free, code only). Run from the film folder: python3 shots/M/make_sil.py
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
A='shots/M/proj/assets/'
def fill_cells(path, prefix, cell=418, n=4):
    im=np.array(Image.open(path).convert('L')).astype(float)
    outs=[];boxes=[]
    for i in range(n):
        c=im[:, i*cell:(i+1)*cell if i<n-1 else im.shape[1]]
        white=c>170
        lab,_=ndi.label(white)
        edge=set(lab[0].tolist())|set(lab[-1].tolist())|set(lab[:,0].tolist())|set(lab[:,-1].tolist()); edge.discard(0)
        out=np.isin(lab,list(edge))
        sil=~out
        sil=ndi.binary_closing(sil,iterations=1)
        ys,xs=np.where(sil); boxes.append((xs.min(),ys.min(),xs.max(),ys.max()))
        outs.append(sil)
    x0=max(0,min(b[0] for b in boxes)-4);y0=max(0,min(b[1] for b in boxes)-4);x1=max(b[2] for b in boxes)+4;y1=max(b[3] for b in boxes)+4
    for i,s in enumerate(outs):
        a=ndi.gaussian_filter(s.astype(float),0.8)
        a=np.clip((a-0.25)/0.5,0,1)[y0:y1,x0:x1]
        rgba=np.zeros(a.shape+(4,),np.uint8); rgba[...,3]=(a*255).astype(np.uint8)
        Image.fromarray(rgba).save(f'{A}{prefix}_{i}.png')
    print(prefix,x1-x0,y1-y0)
fill_cells('art/run_girl.png','girl'); fill_cells('art/run_fox.png','fox')
