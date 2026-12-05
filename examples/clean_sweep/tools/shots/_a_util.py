import sys, pathlib, subprocess, io, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import *
from PIL import ImageEnhance
S=(960,540)
def video():
 p=subprocess.run(['ffmpeg','-v','error','-i',str(ROOT/'art/c01.mp4'),'-vf','scale=960:540:force_original_aspect_ratio=increase,crop=960:540','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True)
 return np.frombuffer(p.stdout,np.uint8).reshape(-1,540,960,3)
def keyed(path):
 im=Image.open(ROOT/path).convert('RGB'); a=np.asarray(im).astype(np.float32); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
 alpha=np.clip(1-(np.minimum(r,b)-g)/75,0,1); alpha[(r>220)&(b>220)&(g<50)]=0
 # neutralize residual magenta in transparent edge pixels
 excess=np.maximum(0,np.minimum(r,b)-g); a[:,:,0]-=excess*(1-alpha)*.75; a[:,:,2]-=excess*(1-alpha)*.75
 return Image.fromarray(np.dstack((np.clip(a,0,255).astype('uint8'),(alpha*255).astype('uint8'))),'RGBA')
def crop(im,cx,cy,zoom,size=S):
 w,h=im.size; bw=min(w,h*16/9)/zoom; bh=bw*9/16; x=max(0,min(w-bw,cx*w-bw/2)); y=max(0,min(h-bh,cy*h-bh/2))
 return im.transform(size,Image.Transform.EXTENT,(x,y,x+bw,y+bh),Image.Resampling.BICUBIC)
def finish(im,n):
 im=im.convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
 return grain(np.asarray(im,dtype=np.float32)/255,n,0.02)
def sprite(im,width):
 bbox=im.getbbox(); im=im.crop(bbox); return im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS)
def put(base,top,x,y): base.paste(top,(int(x),int(y)),top)
