from _c_util import *
import subprocess
raw=subprocess.run(['ffmpeg','-v','error','-i',str(ROOT/'art/c17.mp4'),'-vf','scale=680:382:force_original_aspect_ratio=increase,crop=680:382','-frames:v','132','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
frames=np.frombuffer(raw,np.uint8).reshape(-1,382,680,3)
anchor=Image.open(ROOT/'art/k18.png').convert('RGB')
ticker='CAUSE UNKNOWN  •  CYBER ATTACK SUSPECTED  •  THOUSANDS OF CITY ROBOTS STOP WORK  •  '
def frame(t,n):
    im=Image.new('RGB',(960,540),(8,27,51)); d=ImageDraw.Draw(im)
    im.paste(Image.fromarray(frames[min(n*len(frames)//132,len(frames)-1)]).resize((675,380)),(10,55))
    im.paste(cover(anchor,(260,380),1.25+t*.012,(.5,.38)),(690,55))
    d=ImageDraw.Draw(im); slide=int(100*(1-ease(t/.4)))
    d.rectangle((10,55+slide,95,88+slide),fill=(191,24,34)); txt(d,(52,71+slide),'LIVE',25,'white',anchor='mm')
    d.rectangle((760,5,950,48),fill=(14,63,112)); txt(d,(855,25),'CITY 24',30,'white',anchor='mm')
    d.rectangle((0,437+slide,960,495+slide),fill=(248,250,252)); txt(d,(28,465+slide),'JANITOR ROBOTS WALK INTO FIRE',40,(12,32,55),anchor='lm')
    d.rectangle((0,495+slide,960,540+slide),fill=(174,21,35))
    f=font(FONT_SEMI,28); tw=int(f.getlength(ticker)); offset=int(t*125)%tw
    for x in (-offset,tw-offset,2*tw-offset): d.text((x,500+slide),ticker,font=f,fill='white')
    im=cover(im,(960,540),1+t*.002,(.5,.5))
    return finish(im,n)
if __name__=='__main__': render('s17',frame)
