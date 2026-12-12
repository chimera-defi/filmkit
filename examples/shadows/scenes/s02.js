SCENES.s02=(g,t,K,flat)=>{
  const {seq,path,ink,paper,gloss,dot,title}=K,{cos,sin}=Math;
  if(!flat && t<1) {
    title(g,'A hand. A shadow.');
    const hand=new Path2D('M-97 410 L-99 256 Q-102 199 -175 109 L-294 -62 Q-298 -129 -227 -100 L-137 -13 L-169 -275 Q-152 -351 -93 -294 L-46 -80 L-42 -354 Q-7 -422 40 -351 L39 -81 L83 -292 Q135 -351 161 -276 L129 -45 L180 -193 Q237 -248 253 -177 L206 88 Q200 155 108 246 L127 410 Z');
    for(let i=0;i<2;i++) {
      g.save(); g.translate(i?-93:130,24); g.rotate((i?-.34:.32)+.16*sin(t*6));
      g.fillStyle=i?'#ff8b38':ink; g.lineWidth=15; g.strokeStyle=paper;
      g.stroke(hand);g.fill(hand);g.restore();
    }
    return;
  }
  if(!flat) title(g,'A 4D cube’s shadow');
  g.scale(.87,.87);
  const a=.47+.25*sin(t*1.9),b=.47+.12*cos(t*2);
  const pts=seq(16,i=>{
    const x=i&1?1:-1,y=i&2?1:-1,z=i&4?1:-1,s=(i&8?122:301);
    return [s*(x*cos(a)-z*sin(a)),s*(y*cos(b)+(x*sin(a)+z*cos(a))*sin(b))];
  });
  const edges=(shadow)=>{
    for(let i=0;i<16;i++) for(const bit of [1,2,4,8]) if(!(i&bit))
      path(g,[pts[i],pts[i+bit]],null,shadow?ink:flat?(bit===8?'#5332ad':ink):bit===8?'#ffe135':i&8?'#ff7eee':'#65ffed',shadow?26:11);
  };
  if(!flat) {
    g.save(); g.translate(58*sin(t*3),66); g.transform(1,0,.13*cos(t*4),.96,0,0); edges(true); g.restore();
    edges(true);
  }
  edges(false);
  pts.forEach(([x,y],i)=>flat?dot(g,x,y,17,paper,ink):gloss(g,x,y,24,i*24+94*t));
  if(!flat) K.ant(g,t,-357,530,274,-.12);
};
