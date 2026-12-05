import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import *
import colorsys, math
base=load('art/k08.png'); ih,iw=base.shape[:2]
def frame(t,n):
    im=Image.fromarray(to_u8(base)).convert('RGBA'); layer=Image.new('RGBA',im.size); d=ImageDraw.Draw(layer)
    if t>=1.2:
        fade=ease((t-1.2)/.25); white=ease((t-2.8)/.4)
        for cx in (640,1030):
            cy=452; r=85
            for x in range(-r,r+1,3):
                hue=((x+r)/(2*r)+t*.65)%1; rgb=colorsys.hsv_to_rgb(hue,.95,1); rgb=tuple(int(255*(v*(1-white)+white)) for v in rgb)
                dy=int((max(0,r*r-x*x))**.5); d.line((cx+x,cy-dy,cx+x,cy+dy),fill=rgb+(int(225*fade),),width=3)
            d.ellipse((cx-60,cy-66,cx-27,cy-52),fill=(255,255,255,220))
        layer=layer.filter(ImageFilter.GaussianBlur(2)); glow=layer.filter(ImageFilter.GaussianBlur(38)); glow.putalpha(glow.getchannel('A').point(lambda a:int(a*.5))); im=Image.alpha_composite(im,glow); im=Image.alpha_composite(im,layer)
    img=np.asarray(im.convert('RGB')).astype(np.float32)/255
    img=cam(img,.5+.004*math.sin(t),.48,1.5-.42*min(t/4.5,1))
    return grain(img,n,.02)
if __name__=='__main__': render('s08',frame)
