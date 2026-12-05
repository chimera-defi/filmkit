from _a_util import *
photo=Image.open(ROOT/'art/k04.png').convert('RGB'); iw,ih=photo.size
# Pixel coordinates measured from the supplied image: two crosswalk pedestrians and the orange robot.
targets=[(.326,.305),(.682,.395),(.843,.425)]
print('scan targets:',[(t,(round(x*iw),round(y*ih))) for t,(x,y) in zip((.4,2.,3.6),targets)])
def frame(t,n):
 cx,cy,z=.68,.38,1.25
 for start,(x,y) in zip((.4,2.,3.6),targets):
  e=ease((t-start)/.45); cx=cx+(x-cx)*e; cy=cy+(y-cy)*e; z=z+(2.2-z)*e
 if t>4.3: z+=.15*min((t-4.3)/2.2,1)+.12*ease((t-6.2)/.3)
 im=crop(photo,cx,cy,z)
 if t>.85: im=im.filter(ImageFilter.UnsharpMask(radius=1,percent=60,threshold=3))
 hud=Image.new('RGBA',(1920,1080)); d=ImageDraw.Draw(hud); fade=1-ease((t-6.2)/.3); col=(190,245,240,int(190*fade)); d.line((940,540,980,540),fill=col,width=2); d.line((960,520,960,560),fill=col,width=2)
 d.text((65,52),'TARGET SEARCH',font=font(FONT_MONO,24),fill=col)
 for i in range(9): d.line((1830,300+i*55,1855+(i%2)*12,300+i*55),fill=col,width=2)
 idx=2 if t>=3.6 else 1 if t>=2 else 0 if t>=.4 else -1
 if idx>=0:
  start=(.4,2.,3.6)[idx]; progress=ease((t-start-.3)/.25)
  # Subject's exact position under the clamped camera crop.
  bw=min(iw,ih*16/9)/z; bh=bw*9/16; x0=max(0,min(iw-bw,cx*iw-bw/2)); y0=max(0,min(ih-bh,cy*ih-bh/2)); tx=(targets[idx][0]*iw-x0)/bw*1920; ty=(targets[idx][1]*ih-y0)/bh*1080
  color=(255,80,74) if idx<2 else ((90,255,160) if t>=4.3 else (225,255,250)); rgba=(*color,int(240*fade)); radius=110+(12*(1-ease((t-4.3)/.4)) if idx==2 and t>=4.3 else 0)
  d.arc((tx-radius,ty-radius,tx+radius,ty+radius),-90,-90+360*progress,fill=rgba,width=11)
  if progress>.7: d.text((tx+radius+24,ty-28),'TARGET ACQUIRED' if idx==2 and t>=4.3 else ('NO MATCH' if idx<2 else ''),font=font(FONT_MONO,46),fill=rgba)
 hud=hud.resize(S,Image.Resampling.LANCZOS); im=Image.alpha_composite(im.convert('RGBA'),hud).convert('RGB')
 if any(0<=t-s<1/24 for s in (.4,2.,3.6)): im=Image.blend(im,Image.new('RGB',S,'white'),.65)
 return finish(im,n)
if __name__=='__main__': render('s04',frame)
