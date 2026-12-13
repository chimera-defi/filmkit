SCENES.s04=(g,t,K,flat)=>{
  const {ink,paper,grid,text,mark,path}=K;
  if(flat) {
    for(let i=0;i<2;i++) {
      text(g,['5 = (2+i)(2−i)','13 = (3+2i)(3−2i)'][i],0,-235+205*i,114,ink,1010);
      K.dot(g,-210+420*i,240,119+6*Math.cos(4*t+i),ink);
      text(g,i?'7':'3',-210+420*i,240,153,paper);
    }
    return;
  }
  const n=t<1.5?0:1, x=n+2,y=n+1,d=102;
  K.title(g,n?'13 = (3+2i)(3−2i)':'5 = (2+i)(2−i)',-527,108);
  grid(g,t,false,d,4);
  for(const s of [-1,1]) {
    const a=s*y*d*FK.prog(t-n*1.5,0,.57,'out3');
    path(g,[[0,0],[x*d,a]],null,s>0?'#64eeff':'#fff34f',13);
    mark(g,x*d,a,t,false,s*4);
    if(Math.abs(a)>80) text(g,`${x}${s>0?'−':'+'}${n?'2':''}i`,x*d,a+s*76,74,paper,270,18);
  }
  g.save(); g.translate(-245,-124); g.rotate(-.11+.045*Math.sin(t*5));
  K.dot(g,12,17,139,ink);
  K.dot(g,0,0,139,'#fff64b',paper,11);
  text(g,n?'13':'5',0,0,167,ink,205); g.restore();
  K.ant(g,t,-248,455,275);
};
