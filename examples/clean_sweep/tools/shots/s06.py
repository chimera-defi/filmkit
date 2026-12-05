import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import *
import subprocess
raw = subprocess.run(['ffmpeg','-v','error','-i',str(ROOT/'art/c06.mp4'),'-vf','scale=960:540:force_original_aspect_ratio=increase,crop=960:540','-frames:v','120','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
frames = np.frombuffer(raw,np.uint8).reshape(-1,540,960,3)
lines=['[    0.000000] Linux version 6.8.0-jx7 ...','[  OK  ] Started Journal Service.','[  OK  ] Reached target Network.','mounting /dev/nvme0n1p2 ...','loading motor_ctl.ko','vision: lenses calibrated','0x0000f8a2  4e 1f 82 90','[  OK  ] actuator bus online','0x0000f8b0  7a 03 6c 01','sweep.service: initialized']
f=font(FONT_MONO_REG,23)
def frame(t,n):
    a=frames[min(n,len(frames)-1)].astype(np.float32)/255
    img=cam(a,.5,.5,1+.05*min(t/5,1))
    im=Image.fromarray(to_u8(img)); panel=im.crop((1290,120,1880,960)).filter(ImageFilter.GaussianBlur(4)); panel=Image.blend(panel,Image.new('RGB',panel.size),.55); im.paste(panel,(1290,120)); d=ImageDraw.Draw(im)
    flash=max(0,1-abs(t-3.6)/.16); d.rectangle((1290,120,1880,960),outline=(int(145+110*flash),int(205+50*flash),int(205+50*flash)),width=1)
    if t<2.4:
        count=int(t*32)+4; start=max(0,count-32)
        for j in range(start,count): d.text((1310,140+(j-start)*25),lines[j%len(lines)],font=f,fill=(154,220,180))
    else:
        F=font(FONT_MONO,42)
        d.text((1310,400),'jx7@sweeper:~$',font=F,fill=(157,229,182))
        B=font(FONT_MONO,72); s='Time to make our move.'; k=max(0,min(len(s),int((t-2.7)/.6*len(s))))
        l1,l2=s[:min(k,13)],s[13:k] if k>13 else ''
        d.text((1310,480),l1,font=B,fill=(245,255,245)); d.text((1310,570),l2,font=B,fill=(245,255,245))
        x=1310+int(B.getlength(l2 if k>13 else l1)); yy=570 if k>13 else 480
        if int(t*2)%2==0: d.rectangle((x+6,yy+8,x+40,yy+76),fill=(191,255,206))
    return grain(np.asarray(im).astype(np.float32)/255,n,.02)
if __name__=='__main__': render('s06',frame)
