SCENES.s10=(g,t,K,flat)=>{
  const {text,ink,paper,grid,path,mark,seq}=K;
  if(flat) {
    text(g,'Curves ordered by height',0,-282,78,ink,1000);
    text(g,'< 66',0,-10+9*Math.sin(3*t),359,ink);
    text(g,'on average',0,268,98,ink);
    return;
  }
  K.title(g,'Siegel: finitely many per curve',-540,69);
  const b=1+Math.floor(t),d=74;
  grid(g,t,false,d,5);
  path(g,seq(301,i=>{
    const y=i/30-5;
    return [Math.cbrt(y*y-b)*d,-y*d];
  }),null,'#ffec50',13);
  for(let x=-5;x<=5;x++) for(let y=-5;y<=5;y++)
    if(y*y===x*x*x+b) mark(g,x*d,-y*d,t,false,x+y);
  text(g,'y² = x³ + '+b,0,486,87,paper,950,19);
};
