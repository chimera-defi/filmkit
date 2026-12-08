(() => {window.SCENES=window.SCENES||{};window.SCENES.k06=(g,t,K)=>{const C=K.C,p=FK.prog(t,0,1.8,'out3'),x=160+760*.568*p;K.txt(g,'EXPONENT OF rad',540,130,68,C.ink);
 K.line(g,160,530,920,530,10,C.ink);[1,2].forEach((n,i)=>{let xx=160+i*760;K.line(g,xx,505,xx,560,8,C.ink);K.txt(g,String(n),xx,635,72,C.ink);});
 K.line(g,160,235,160,510,6,C.grey,1,1,{dash:[14,14]});K.tag(g,'c = rad¹ : the dotted line',540,285,790,90,C.sky,48);
 K.blob(g,x,530,35+2*Math.sin(t*3),C.orange);K.txt(g,'1.57',x,465,65,C.ink);K.tag(g,'4375 ≈ 210^1.57',540,780,800,115,C.orange,70);K.tag(g,'ours',540,925,190,70,C.mustard,46);
};})();
