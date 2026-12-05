from _c_util import *
def frame(t,n):
    im=Image.new('RGB',(960,540),(2,3,5)); d=ImageDraw.Draw(im)
    rng=np.random.default_rng(103)
    for i in range(24):
        x=rng.uniform(0,960); y=(rng.uniform(0,540)-t*rng.uniform(10,40))%540
        d.ellipse((x,y,x+2,y+2),fill=(110,45,13))
    scale=1+.08*(1-ease(t/.25))+.07*ease(t/3)
    f=font(FONT_BOLD,int(110*scale)); s='CLEAN SWEEP'; spacing=6; width=sum(f.getlength(c)+spacing for c in s)-spacing; x=(960-width)/2
    for c in s:
        if n<2:
            d.text((x-3,195),c,font=f,fill=(100,30,30)); d.text((x+3,195),c,font=f,fill=(20,85,100))
        d.text((x,195),c,font=f,fill=(248,248,245)); x+=f.getlength(c)+spacing
    d.rectangle((220,330,740,333),fill=(255,122,26))
    return finish(im,n)
if __name__=='__main__': render('s20',frame)
