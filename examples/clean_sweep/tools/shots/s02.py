from _a_util import *
frames=video(); bg=Image.fromarray(frames[60]).filter(ImageFilter.GaussianBlur(18)); _k=keyed('art/k02.png'); _bb=_k.getbbox(); drone=sprite(_k,672); _sc=672/(_bb[2]-_bb[0])
LX=(144+(475-_bb[0])*_sc)/960; LY=(195+(645-_bb[1])*_sc)/540
def frame(t,n):
 im=Image.new('RGB',S); shift=int(t*260)%960; im.paste(bg,(-shift,0)); im.paste(bg,(960-shift,0))
 # Horizontal streaming streaks from repeated shifted plate samples.
 im=Image.blend(im,Image.composite(im.transform(S,Image.Transform.AFFINE,(1,0,35,0,1,0)),im,Image.new('L',S,128)),.45)
 put(im,drone,144,195+5*math.sin(t*4))
 z=1+21*ease((t-.8)/1.5); im=crop(im,LX,LY+5*math.sin(t*4)/540,z)
 if t>2.3: im=Image.blend(im,Image.new('RGB',S,(220,255,255)),ease((t-2.3)/.2))
 return finish(im,n)
if __name__=='__main__': render('s02',frame)
