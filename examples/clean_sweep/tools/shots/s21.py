from _c_util import *
lines=['Story, direction, edit and sound: Claude Opus 5.5 (Iris)','Code shots: GPT-6.1 Terra (Codex) and Claude Opus 5.5','Stills: GPT Image 2','Motion: Kling 3   ·   Seedance 2.5   ·   MiniMax Hailuo 2.3','Voices: Kokoro   ·   Made with FilmKit','Original characters. Not affiliated with any studio.']
def frame(t,n):
    im=Image.new('RGB',(960,540),(5,8,11)); d=ImageDraw.Draw(im); a=ease(t/.3); drift=int(t*1.5)
    txt(d,(480,100-drift),'CLEAN SWEEP',40,tuple(int(c*a) for c in (255,132,50)),anchor='mm')
    for i,line in enumerate(lines): txt(d,(480,170+i*56-drift),line,27,tuple(int(c*a) for c in (225,232,232)),anchor='mm')
    return finish(im,n)
if __name__=='__main__': render('s21',frame)
