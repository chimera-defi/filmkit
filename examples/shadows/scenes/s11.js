SCENES.s11=(g,t,K,flat)=>{
  const {ant,grid,text,ink,paper,path}=K;
  if(flat) {
    path(g,[[-493,235],[493,235]],null,ink,12);
    for(let i=-3;i<=3;i++) K.dot(g,i*147,235,i?12:26,ink);
    ant(g,t,0,202-23*Math.abs(Math.sin(t*3)),513);
    text(g,'5',0,334,98,ink);
    return;
  }
  const up=FK.prog(t,0,.92,'inOut3')-FK.prog(t,2.1,3.15,'inOut3');
  const x=-330+660*FK.prog(t,.53,2.8,'inOut3');
  grid(g,t,false,102,4,up);
  for(let i=0;i<5;i++) if(t>=.62+i*.29) K.mark(g,102*(i-2),-102*up,t,false,i);
  ant(g,t,x,-204*up-18*Math.abs(Math.sin(t*7)),219,.04,t>=2.35);
  K.title(g,'Step up. Count grid points.',-532,79);
  text(g,'Step back down. That is the map.',0,473,66,paper,938,18);
};
