from _c_util import *
base=Image.open(ROOT/'art/k19b.png').convert('RGB')
# Actual screen inner corners, measured on the supplied 1672 x 941 artwork.
quad=[(1114,262),(1327,251),(1322,439),(1110,430)]
def coeffs(dst,src):
    a=[]; b=[]
    for (x,y),(u,v) in zip(dst,src):
        a.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]); b.extend([u,v])
    return np.linalg.solve(np.array(a),np.array(b))
C=coeffs(quad,[(0,0),(1280,0),(1280,800),(0,800)])
lines=['> plan segment 7/9: city.janitors.override ... done','> broadcast: reboot ok (4,812 units)','> next: segment 8']
def frame(t,n):
    im=base.copy(); terminal=Image.new('RGB',(1280,800),(22,74,42)); d=ImageDraw.Draw(terminal)
    for i,line in enumerate(lines):
        count=max(0,min(len(line),int((t-i*.8)*len(line)/.75)))
        if count: txt(d,(45,70+i*115),line[:count],31,(215,255,225),True)
    if int(t*2)%2==0: d.rectangle((45+min(len(lines[-1]),max(0,int((t-1.6)*len(lines[-1])/.75)))*19,410,64+min(len(lines[-1]),max(0,int((t-1.6)*len(lines[-1])/.75)))*19,448),fill=(180,255,200))
    warped=terminal.transform(base.size,Image.Transform.PERSPECTIVE,C,Image.Resampling.BICUBIC)
    mask=Image.new('L',base.size); ImageDraw.Draw(mask).polygon(quad,fill=255); im.paste(warped,(0,0),mask)
    d=ImageDraw.Draw(im,'RGBA'); rng=np.random.default_rng(77)
    for i in range(24):
        x,y=rng.uniform(370,1000),rng.uniform(100,700); y=(y-t*(8+i%6))%700
        d.ellipse((x,y,x+2,y+2),fill=(186,255,201,100))
    for i in range(9):
        x=826+(i%3)*14; y=180+i*36
        if (n//(8+i*2)+i)%3: d.ellipse((x,y,x+4,y+4),fill=(90,255,130,220))
    im=cover(im,(960,540),1+.22*ease(t/4.5),(.5+.08*ease(t/4.5),.5-.04*ease(t/4.5)))
    return finish(im,n)
if __name__=='__main__': render('s18',frame)
