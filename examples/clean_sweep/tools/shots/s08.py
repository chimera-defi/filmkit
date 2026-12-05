import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import *
import colorsys, math
base=load('art/k08.png'); ih,iw=base.shape[:2]
EYES=((660,343),(996,343)); R=60
yy,xx=np.mgrid[0:ih,0:iw].astype(np.float32)
RAD=[np.sqrt((xx-cx)**2+(yy-cy)**2)/R for cx,cy in EYES]
ANG=[np.arctan2(yy-cy,xx-cx) for cx,cy in EYES]
def frame(t,n):
    img=base.copy()
    if t>=1.2:
        on=ease((t-1.2)/.25); white=ease((t-2.8)/.4); flick=1-.12*(np.sin(t*37)>.6)
        for r,a in zip(RAD,ANG):
            core=np.clip(1.15-r,0,1)**.8; halo=np.exp(-(np.maximum(r-.9,0))**2*3)*.35
            hue=(t*.55+a/(2*np.pi)+r*.3)%1
            h6=hue*6; c=np.stack([np.clip(abs(h6-3)-1,0,1),np.clip(2-abs(h6-2),0,1),np.clip(2-abs(h6-4),0,1)],-1)
            col=c*(1-white)+white
            light=(core*1.1+halo)[...,None]*col*on*flick
            img=img+light*(1-.35*img)   # emissive behind the glass: reflections stay
    img=cam(img,.5+.004*math.sin(t),.40,1.5-.42*ease(t/4.5))
    return grain(img,n,.02)
if __name__=='__main__': render('s08',frame)
