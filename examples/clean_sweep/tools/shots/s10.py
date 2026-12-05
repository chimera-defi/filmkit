import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import *
import math
base=load('art/k10.png'); f=font(FONT_MONO,84); f2=font(FONT_MONO,70)
caption_layer=text_layer(['ERROR NOTICED IN OPERATING SYSTEM.','RUNNING REBOOT.'],80)
shadow=np.asarray(Image.fromarray(to_u8(caption_layer)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32)/255; shadow[...,:3]=0; shadow[...,3]*=.85

def frame(t,n):
    im=Image.fromarray(to_u8(base)).convert('RGBA'); layer=Image.new('RGBA',im.size); d=ImageDraw.Draw(layer)
    # Text is clipped to the actual dark panel, above the orange trim.
    mask=Image.new('L',im.size); md=ImageDraw.Draw(mask); md.polygon([(742,287),(1224,302),(1224,498),(742,497)],fill=255)
    txt=Image.new('RGBA',im.size); td=ImageDraw.Draw(txt)
    if t<2.8:
        msg='ERROR NOTICED IN OPERATING SYSTEM'; x=int(1230-t*900); td.text((x,345),msg,font=f,fill=(255,158,30,255))
    elif int((t-2.8)*3)%2==0: td.text((983,345),'RUNNING',font=f2,fill=(255,165,35,255),anchor='mt'); td.text((983,420),'REBOOT',font=f2,fill=(255,165,35,255),anchor='mt')
    # Dot matrix modulation.
    dots=Image.new('L',im.size); dd=ImageDraw.Draw(dots)
    for y in range(288,498,5):
        for x in range(742,1224,5): dd.ellipse((x,y,x+2,y+2),fill=255)
    from PIL import ImageChops
    txt.putalpha(ImageChops.multiply(ImageChops.multiply(txt.getchannel('A'),mask),dots)); im=Image.alpha_composite(im,txt)
    pulse=max(0,math.sin(t*15))*.7; d.ellipse((740,140,1020,225),fill=(255,100,10,int(65*pulse))); layer=layer.filter(ImageFilter.GaussianBlur(20)); im=Image.alpha_composite(im,layer)
    shake=sum(math.exp(-(t-b)*10)*math.sin((t-b)*65) for b in (.3,.95) if 0<=t-b<.4)
    img=cam(np.asarray(im.convert('RGB')).astype(np.float32)/255,.5+shake*.004,.52+shake*.003,1+.12*t/4.5)
    a=ease((t-.2)/.15)*ease((4.5-t)/.15); h,w=caption_layer.shape[:2]; x=(W-w)//2; y=H-150-h
    img=over(over(img,shadow,x,y,a),caption_layer,x,y,a)
    return grain(img,n,.02)
if __name__=='__main__': render('s10',frame)
