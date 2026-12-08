(() => { window.SCENES = window.SCENES || {}; window.SCENES.k01 = (g,t,K) => {
 const C=K.C, P=(a,b,e='out3')=>FK.prog(t,a,b,e);
 for(let i=0;i<900;i++){const x=(FK.hash(i,1)*1080+t*(60+FK.hash(i,3)*140))%1080,y=70+FK.hash(i,2)*870; g.fillStyle='rgba(244,241,234,.6)'; g.fillRect(x,y,6+FK.hash(i,4)*6,6);}
 const z=1+.018*Math.min(t,3)+.012*Math.sin(t*9)*Math.exp(-t*2); K.note(g,540,285,900*z,420*z,C.orange); K.txt(g,'1 + 4374',540,285-60*z,185*z,C.ink); K.txt(g,'= 4375',540,285+105*z,185*z,C.ink);
 K.note(g,540,630,960,140,C.steel); K.txt(g,'136,785,886 sums',540,630,86,C.ink);
 K.tag(g,'ours · coprime, c up to 30,000',540,745,780,70,C.mustard,42);
 const p=P(.5,1.2,'outBack'); if(p>.01) K.tag(g,'c beats rad?',540,850,640,110,C.cobalt,68,{sc:p});
}; })();
