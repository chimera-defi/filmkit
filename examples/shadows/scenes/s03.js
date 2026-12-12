SCENES.s03=(g,t,K,flat)=>{
  const {grid,text,ink,paper,mark,path}=K;
  const p=flat?1:FK.prog(t,.35,1.82,'inOut3'), d=103;
  if(!flat) K.title(g,'Add a direction.');
  grid(g,t,flat,d,4,p);
  const c=flat?ink:'#ffef32';
  path(g,[[0,0],[2*d,0],[2*d,-3*d*p]],null,c,12);
  mark(g,2*d,-3*d*p,t,flat);
  text(g,p>.95?'2 + 3i':'2',2*d,-3*d*p-69,68,c,290,flat?0:18);
  if(p>.95) text(g,'i',-44,-d,65,c,100,flat?0:15);
  if(!flat) K.ant(g,t,-248,1-2*p*d,216);
};
