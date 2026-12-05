# Paper gull silhouette cycle (4 frames, black on transparent, faces right). Run from the film folder: python3 shots/M0/make_gull.py
import math
from PIL import Image, ImageDraw
S=4; W,H=460,400
def frame(a, path):
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    cx,cy=230,262
    def P(x,y): return (x*S,y*S)
    # body + tail + head with beak (faces right)
    d.polygon([P(cx-70,cy+2),P(cx-30,cy-22),P(cx+40,cy-22),P(cx+78,cy-34),P(cx+104,cy-30),P(cx+130,cy-24),P(cx+104,cy-20),P(cx+84,cy-6),P(cx+40,cy+22),P(cx-20,cy+24),P(cx-92,cy+22),P(cx-110,cy+34),P(cx-98,cy+10)],fill=255)
    d.ellipse([P(cx+58,cy-48),P(cx+98,cy-14)],fill=255)
    def wing(sgn, sc, off):
        # swept wing: root at body top, tip at angle a, curved leading edge, scalloped trailing edge
        L=190*sc; ang=math.radians(a)
        rx,ry=cx-6+off,cy-18
        tx,ty=rx-L*0.35*math.cos(ang)*0+(-40*sc), ry-L*math.sin(ang)
        tx=rx-60*sc*math.cos(ang)-20; 
        lead=[(rx+34,ry),(rx+10-L*0.1,ry-L*0.55*math.sin(ang)-8),(tx+6,ty)]
        trail=[(tx-6,ty+14),(rx-60,ry-L*0.45*math.sin(ang)+22),(rx-48,ry+6),(rx-8,ry+14),(rx+28,ry+8)]
        d.polygon([P(*p) for p in lead+trail],fill=255)
    wing(1,0.82,22); wing(1,1.0,0)
    im=im.resize((W,H),Image.LANCZOS)
    out=Image.new('RGBA',(W,H),(0,0,0,0)); out.putalpha(im.point(lambda v:255 if v>150 else (0 if v<60 else int((v-60)*255/90))))
    out.save(path)
for i,a in enumerate([62,22,-28,22]): frame(a,f'shots/M0/proj/assets/gull_{i}.png')
