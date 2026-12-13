SCENES.s05=(g,t,K,flat)=>{
  const {grid,mark,dot,ink,paper,path}=K;
  const d=flat?78:84, n=flat?(t<1.25?5:13):25;
  if(!flat) K.title(g,'x² + y² = 25',-535,118);
  grid(g,t,flat,d,flat?4:5);
  dot(g,0,0,d*Math.sqrt(n),null,flat?ink:'#faff63',11);
  let i=0;
  for(let x=-5;x<=5;x++) for(let y=-5;y<=5;y++) if(x*x+y*y===n) {
    if(x>0&&x<y) path(g,[[0,0],[x*d,0],[x*d,-y*d],[0,0]],null,flat?ink:'#ff78c7',9);
    mark(g,x*d,-y*d,t,flat,i++);
  }
  if(flat) K.text(g,'x² + y² = '+n,0,382,76,ink);
  else K.text(g,'12 grid points',0,488,76,paper,900,20);
};
