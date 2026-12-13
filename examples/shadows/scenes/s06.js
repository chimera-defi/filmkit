SCENES.s06=(g,t,K,flat)=>{
  const {donut,ant,ink,paper,path,dot}=K;
  if(flat) {
    g.save(); g.translate(-175,0); g.scale(.75,.75); donut(g,t,true,.76); g.restore();
    const r=174+10*Math.sin(t*3);
    path(g,[[-180,-232],[295,-r], [295,r],[-180,-140]],paper,ink,6);
    dot(g,-175,-186,54,null,ink,9);
    dot(g,295,0,r,paper,ink,12);
    g.save(); g.clip();
    for(let i=-3;i<=3;i++) {
      path(g,[[85,i*53],[500,i*53]],null,ink,4);
      path(g,[[295+i*53,-210],[295+i*53,210]],null,ink,4);
    }
    ant(g,t,295,52,171); g.restore(); return;
  }
  K.title(g,'How flat is a donut?',-533);
  const a=.91+.16*Math.sin(2*t),u=-1.57+.56*Math.sin(1.7*t);
  const x=302*Math.cos(u),y=302*Math.sin(u)*Math.cos(a)-144*Math.sin(a);
  g.save(); g.translate(0,68); donut(g,t,false,a);
  dot(g,x,y,69,'#1c063675',paper,6,26);
  ant(g,t,x,y,228,.06); g.restore();
  K.text(g,'Zoom in.',0,517,88,paper,850,18);
};
