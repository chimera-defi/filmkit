(() => { window.SCENES = window.SCENES || {}; window.SCENES.k01 = (g,t,K) => {
 const C=K.C, P=(a,b,e='out3')=>FK.prog(t,a,b,e);
 for(let i=0;i<900;i++){const x=(FK.hash(i,1)*1080+t*(25+FK.hash(i,3)*55))%1080,y=70+FK.hash(i,2)*870; g.fillStyle='rgba(244,241,234,.5)'; g.fillRect(x,y,6+FK.hash(i,4)*6,6);}
 K.note(g,540,405,940,290,C.steel); K.txt(g,'136,785,886',540,430,132,C.ink); K.txt(g,'sums checked, a + b = c',540,510,48,C.ink);
 K.tag(g,'ours',540,625,200,72,C.mustard,48);
 const p=P(.3,1,'outBack'); if(p>.01){K.blob(g,240,790,18+4*Math.sin(t*3),C.orange); K.tag(g,'c beats rad?',610,790,540,110,C.orange,68,{sc:p});}
}; })();
