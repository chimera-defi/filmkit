from _c_util import *
lines=['Awaiting your signal or','continuing as requested.','In 3, 2, 1...','Next plan segment initiated.']
def frame(t,n):
    im=Image.new('RGB',(960,540),(3,13,9)); d=ImageDraw.Draw(im)
    counts=[min(len(lines[0]),max(0,int(t*len(lines[0])/.55))),min(len(lines[1]),max(0,int((t-.58)*len(lines[1])/.55))),0,0]
    if t>=1.8: counts[2]=5
    if t>=2.4: counts[2]=8
    if t>=3.0: counts[2]=len(lines[2])
    if t>=3.6: counts[3]=len(lines[3])
    txt(d,(80,82),'jx7@sweeper:~$ Time to make our move.',30,(70,125,92),True)
    for i,line in enumerate(lines): txt(d,(80,150+i*64),line[:counts[i]],38,(225,255,235) if i==3 else (143,242,179),True)
    i=max((j for j,c in enumerate(counts) if c),default=0)
    if int(t*2)%2==0: d.rectangle((80+counts[i]*23,157+i*64,100+counts[i]*23,193+i*64),fill=(170,255,200))
    for y in range(0,540,4): d.line((0,y,960,y),fill=(0,5,3),width=1)
    im=cover(im,(960,540),1+.15*t/5,(.43,.52))
    if t>=4.7:
        a=max(0,1-(t-4.7)/.3); im=Image.blend(Image.new('RGB',im.size),im,a)
        d=ImageDraw.Draw(im); rng=np.random.default_rng(n)
        for _ in range(5):
            y=int(rng.integers(0,540)); d.rectangle((0,y,960,y+int(rng.integers(1,5))),fill=(0,int(60*a),int(35*a)))
    return finish(im,n)
if __name__=='__main__': render('s19',frame)
