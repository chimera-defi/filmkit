(() => {window.SCENES=window.SCENES||{};window.SCENES.k04=(g,t,K)=>{const C=K.C, data=[['1 + 4374 = 4375','1.568'],['1 + 2400 = 2401','1.456'],['3 + 125 = 128','1.427'],['625 + 2048 = 2673','1.361'],['289 + 6272 = 6561','1.338']];
 K.txt(g,'TOP FIVE  ·  QUALITY q',410,100,58,C.ink); K.tag(g,'ours',920,95,160,65,C.mustard,44);
 data.forEach((d,i)=>{const start=(4-i)*.32,p=FK.prog(t,start,start+.65,'out3'),x=540+(1-p)*1050,y=210+i*155,fill=i===0?C.orange:C.steel;K.note(g,x,y,940,i===0?132:120,fill,{border:6});K.txt(g,`${i+1}`,x-405,y+18,66,C.ink);K.txt(g,d[0],x-315,y+17,50,C.ink,{al:'left'});K.txt(g,`q ${d[1]}`,x+300,y+17,48,C.ink);});
};})();
