(() => { window.SCENES = window.SCENES || {}; window.SCENES.k01 = (g,t,K) => {
 const C=K.C, P=(a,b,e='out3')=>FK.prog(t,a,b,e);
 for(let i=0;i<900;i++){const x=(FK.hash(i,1)*1080+t*(25+FK.hash(i,3)*55))%1080,y=70+FK.hash(i,2)*870; g.fillStyle='rgba(244,241,234,.4)'; g.fillRect(x,y,6+FK.hash(i,4)*6,6);}
 K.note(g,540,270,960,460,C.orange); K.txt(g,'1 + 4374',540,205,200,C.ink); K.txt(g,'= 4375',540,385,200,C.ink);
 K.note(g,540,630,960,140,C.steel); K.txt(g,'136,785,886 sums',540,630,86,C.ink);
 K.tag(g,'ours',540,745,200,70,C.mustard,46);
 const p=P(.5,1.2,'outBack'); if(p>.01) K.tag(g,'c beats rad?',540,850,640,110,C.cobalt,68,{sc:p});
}; })();
