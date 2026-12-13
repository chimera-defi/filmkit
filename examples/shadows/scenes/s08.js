SCENES.s08=(g,t,K,flat)=>{
  const {path,dot,polar,seq,hue,ink,paper,gloss}=K,{sin,cos,exp}=Math;
  if(!flat) K.title(g,'Kaluza’s idea · 1921',-536,85);
  // A symbolic gravity well and a travelling wave curl around a compact direction.
  for(let i=-7;i<=7;i++) for(const swap of [0,1]) {
    const pts=seq(65,j=>{
      const a=i*44,b=(j-32)*9.625,x=swap?b:a,y=swap?a:b;
      return [(x-y)*.77,59+(x+y)*.41+279*exp(-(x*x+y*y)/19600)];
    });
    path(g,pts,null,flat?ink:hue(i*9+200+t*28),5);
  }
  const y=-71+25*sin(4*t);
  if(flat) dot(g,0,y,115,ink); else gloss(g,0,y,122,319+30*t);
  for(let i=0;i<2;i++) {
    const arc=seq(181,k=>{
      const a=k*Math.PI/180+i*Math.PI,r=332+32*sin(16*a-7*t);
      return [cos(a)*r,-115+sin(a)*.4*r+53*cos(16*a-7*t)];
    });
    path(g,arc,null,ink,29); path(g,arc,null,flat?paper:'#fffd56',15);
  }
  if(!flat) {
    K.ant(g,t,-316,492,245,-.1);
    K.text(g,'Gravity + light?',80,475,77,paper,700,17);
  }
};
