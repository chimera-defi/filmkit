(() => { window.SCENES=window.SCENES||{}; window.SCENES.k02=(g,t,K)=>{
 const C=K.C, rows=[[1,2],[2,3],[1,3],[3,4],[5,8],[1,8],[2,5],[3,5]];
 const rad=n=>{let r=1;for(let p=2;p*p<=n;p++){if(n%p===0){r*=p;while(n%p===0)n/=p;}}return r*(n>1?n:1);};
 K.txt(g,'COPRIME SUMS',540,100,64,C.ink); K.txt(g,'rad: each prime used once',540,165,46,C.sky);
 g.save();g.beginPath();g.rect(30,200,1020,770);g.clip();
 const offset=Math.min(142,t*30);
 rows.forEach(([a,b],i)=>{const c=a+b,r=rad(a*b*c),y=265+i*142-offset; if(y<140||y>1050)return; K.note(g,540,y,960,112,C.steel,{border:5}); K.txt(g,`${a} + ${b} = ${c}`,90,y+17,52,C.ink,{al:'left'}); K.txt(g,`rad = ${r}`,430,y+17,46,C.ink,{al:'left'}); K.tag(g,c>r?'c wins':'rad wins',880,y,220,65,c>r?C.orange:C.green,44); });g.restore();
};})();
