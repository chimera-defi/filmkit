# Sitting silhouettes cut from the r5c still (art/k5c.png): fox and girl, black on transparent. Run from the film folder.
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
im=np.array(Image.open('art/k5c.png').convert('RGB')).astype(float)
R,G,B=im[...,0],im[...,1],im[...,2]; L=im.mean(2)
H,W=L.shape; yy,xx=np.mgrid[:H,:W]
warm=(R-B>45)&(R>95)
def smooth(m,sg=3): return ndi.gaussian_filter(m.astype(float),sg)>0.5
def biggest(r):
    lab,n=ndi.label(r); sz=ndi.sum(r,lab,range(1,n+1)); return lab==(1+int(np.argmax(sz)))
def poly(pts):
    from PIL import ImageDraw
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon(pts,fill=255); return np.array(im)>0
# traced outlines (px of art/k5c.png), checked as an overlay on the still
FOX=[(247, 617), (273, 647), (300, 651), (333, 644), (357, 625), (363, 693), (355, 780), (352, 827), (367, 913), (400, 1007), (453, 1073), (463, 1107), (429, 1147), (253, 1151), (160, 1120), (127, 1033), (133, 940), (173, 847), (207, 767), (227, 693)]
GIRL=[(833, 423), (880, 428), (933, 487), (953, 567), (963, 633), (971, 693), (989, 820), (1029, 940), (1063, 1020), (1033, 1047), (933, 1080), (800, 1087), (693, 1073), (640, 1053), (580, 1063), (563, 1033), (580, 1000), (620, 973), (631, 907), (637, 860), (651, 820), (635, 760), (667, 720), (720, 676), (725, 627), (716, 553), (727, 480), (773, 433)]
def poly(pts):
    from PIL import ImageDraw
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon(pts,fill=255); return np.array(im)>0
fox=poly(FOX); girl=poly(GIRL)
for name,m in(('fox',fox),('girl',girl)):
    ys,xs=np.where(m); x0,y0,x1,y1=xs.min()-6,ys.min()-6,xs.max()+7,ys.max()+7
    a=np.clip((ndi.gaussian_filter(m.astype(float),1.2)-0.3)/0.4,0,1)[y0:y1,x0:x1]
    o=np.zeros(a.shape+(4,),np.uint8); o[...,3]=(a*255).astype(np.uint8)
    Image.fromarray(o).save(f'shots/M/proj/assets/sit_{name}.png'); print(name,x0,y0,x1-x0,y1-y0)
