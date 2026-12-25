SCENES.s09=(g,t,K,flat)=>{
  const {grid,ink,paper,mark,path,text}=K;
  const graph=flat||t>=1.5;
  if(!flat) K.title(g,graph?'y² = x³ − 2':'An elliptic curve',-520,102);
  if(!graph) {
    K.donut(g,t,false); text(g,'Over complex numbers',0,494,76,paper,940,21);
    return;
  }
  const d=flat?62:68;
  g.save();g.translate(-d,0);
  grid(g,t,flat,d,6);
  path(g,K.seq(241,i=>{
    const y=i/20-6;
    return [d*Math.cbrt(y*y+2),-d*y];
  }),null,flat?ink:'#ffef32',13);
  for(const s of [-1,1]) {
    mark(g,3*d,-5*d*s,t,flat,4*s);
    if(flat) {
      g.fillStyle=paper; g.fillRect(3*d+45,-5*d*s-43,250,86);
    }
    // Just right of its own point (x = 3), clear of the marker and the curve.
    text(g,s>0?'(3, 5)':'(3, −5)',3*d+170,-5*d*s,70,flat?ink:paper,230,flat?0:17);
  }
  g.restore();
  if(!flat) text(g,'Two whole-number points',0,479,75,paper,946,20);
};
