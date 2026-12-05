import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import *
import math

def finish(im, n):
    a = np.asarray(im.convert('RGB').resize((W,H), Image.Resampling.BICUBIC)).astype(np.float32)/255
    return grain(a,n,0.02)

def cover(im, size, zoom=1, center=(.5,.5)):
    w,h=size; iw,ih=im.size; bw=min(iw,ih*w/h)/zoom; bh=bw*h/w
    x=min(max(center[0]*iw-bw/2,0),iw-bw); y=min(max(center[1]*ih-bh/2,0),ih-bh)
    return im.transform(size,Image.Transform.EXTENT,(x,y,x+bw,y+bh),Image.Resampling.BICUBIC)

def txt(draw, xy, s, size, color, mono=False, anchor=None):
    draw.text(xy,s,font=font(FONT_MONO if mono else FONT_BOLD,size),fill=color,anchor=anchor)
