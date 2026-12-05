from _a_util import *
frames=video(); drone0=sprite(keyed('art/k02s.png'),600)
def frame(t,n):
 im=crop(Image.fromarray(frames[min(n,107)]),.5,.5,1+.06*min(t/4.5,1))
 k=lerp(1.0,.72,ease(t/4.5)); drone=drone0.resize((int(drone0.width*k),int(drone0.height*k)),Image.Resampling.LANCZOS)
 d=drone.rotate(7*math.sin(t*1.3+.6),Image.Resampling.BICUBIC,expand=True); x=(960-d.width)//2+int(40*math.sin(t*.9)); y=int(lerp(345,305,ease(t/4.5))-d.height//2+6*math.sin(t*2))
 # Subtle translucent propeller blur at the tail.
 disc=Image.new('RGBA',(72,36)); q=ImageDraw.Draw(disc); q.ellipse((4,13,68,23),fill=(160,205,211,45)); disc=disc.filter(ImageFilter.GaussianBlur(4)); put(im,disc,x+d.width//2-36, y+d.height*.77)
 put(im,d,x,y); a=finish(im,n)
 # caption helper fades from zero at t=0; a tiny positive offset makes frame zero visible.
 return caption(a,'IT IS LOOKING FOR SOMEONE.',max(t,.15),0,3.8,size=96,y=110)
if __name__=='__main__': render('s01',frame)
