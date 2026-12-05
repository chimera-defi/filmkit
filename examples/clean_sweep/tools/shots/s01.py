from _a_util import *
frames=video()
def _prep(sp):
 # grade the studio sprite into the overcast plate: lower contrast, cool-grey tint, slight softness
 a=np.asarray(sp).astype(np.float32); rgb=a[...,:3]; al=a[...,3:]
 rgb=(rgb-128)*.88+120; rgb=rgb*.86+np.array([150,156,160])*.14
 sp=Image.fromarray(np.dstack((np.clip(rgb,0,255),al)).astype('uint8'),'RGBA').filter(ImageFilter.GaussianBlur(.8))
 # spinning pusher prop: drop the dark blade pixels around the hub, then a faint translucent disc
 w,h=sp.size; hx,hy,r=w*.5,h*.82,h*.2
 a=np.asarray(sp).astype(np.float32); yy,xx=np.mgrid[0:h,0:w]; d2=(xx-hx)**2+(yy-hy)**2
 lum=a[...,:3].mean(-1); blade=(d2<r*r)&(d2>(r*.14)**2)&(lum<70)
 a[...,3]=np.where(blade,0,a[...,3]); sp=Image.fromarray(a.astype('uint8'),'RGBA')
 disc=Image.new('RGBA',sp.size); q=ImageDraw.Draw(disc); q.ellipse((hx-r,hy-r,hx+r,hy+r),fill=(60,62,66,38))
 disc=disc.filter(ImageFilter.GaussianBlur(3)); sp=Image.alpha_composite(disc,sp)
 return sp
drone0=_prep(sprite(keyed('art/k02s.png'),540))
def frame(t,n):
 im=crop(Image.fromarray(frames[min(n,107)]),.5,.5,1+.06*min(t/4.5,1))
 k=lerp(1.0,.72,ease(t/4.5)); drone=drone0.resize((int(drone0.width*k),int(drone0.height*k)),Image.Resampling.LANCZOS)
 d=drone.rotate(7*math.sin(t*1.3+.6),Image.Resampling.BICUBIC,expand=True); x=(960-d.width)//2+int(40*math.sin(t*.9)); y=int(lerp(380,320,ease(t/4.5))-d.height//2+6*math.sin(t*2))
 put(im,d,x,y); a=finish(im,n)
 return caption(a,'IT IS LOOKING FOR SOMEONE.',max(t,.15),0,3.8,size=96,y=110)
if __name__=='__main__': render('s01',frame)
