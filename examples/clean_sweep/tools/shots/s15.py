import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import *
import math
base=load('art/k16.png',960,540); yy,xx=np.mgrid[0:540,0:960]; rng=np.random.default_rng(42); particles=rng.uniform([0,0,1],[960,540,3],(55,3))
def frame(t,n):
    drop=ease((t-2.3)/.2)*30; mask=np.clip(1-((xx-600)/240)**4,0,1)*np.clip(yy/60,0,1)*np.clip((520-yy)/90,0,1)
    displacement=(45*ease(t/2.3)*mask+drop*mask); sy=np.clip((yy-displacement).astype(int),0,539); sx=np.clip((xx+2*np.sin(yy*.08+t*9)).astype(int),0,959)
    source=base.copy(); hot=ease(t/2.0)*mask[...,None]*np.array([.45,.1,-.05],np.float32); source=source+hot*(source.mean(axis=2,keepdims=True)+.2); fade=ease((t-1.3)/.5); eye=((xx-609)**2+(yy-101)**2)<20**2; source[eye]*=(1-.8*fade)
    img=source[sy,sx].copy(); im=Image.fromarray(to_u8(img)); d=ImageDraw.Draw(im)
    for i,(x,y,s) in enumerate(particles):
        py=(y-t*(32+s*10))%540; px=x+8*math.sin(t*2+i); d.ellipse((px,py,px+s,py+s),fill=(255,150+int(s*20),40))
    for i,x in enumerate((460,510,580,640,700,745)):
        y=200+(t*80+i*47)%180; d.line((x,y,x+1,y+12+int(t*4)),fill=(255,183,45),width=2)
    shake=math.sin(t*90)*math.exp(-(t-2.4)*6)*4 if t>=2.4 else 0
    img=cam(np.asarray(im).astype(np.float32)/255,.5+shake*.003,.5,1+.08*t/3)
    return grain(img,n,.02)
if __name__=='__main__': render('s15',frame)
