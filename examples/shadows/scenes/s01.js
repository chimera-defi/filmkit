SCENES.s01=(g,t,K,flat)=>{
  const {ink,paper,hue,text,dot,path,ant}=K,{sin,cos}=Math;
  if(flat) {
    path(g,[[-498,115],[498,115]],null,ink,13);
    for(let i=-3;i<=3;i++) {
      const x=i*150;
      dot(g,x,115,i?13:35,ink);
      text(g,String(5+i),x,214,78,ink);
    }
    text(g,'5',0,-126+18*cos(t*4),378,ink);
    return;
  }
  // One continuous outline. The bottom of the bowl and the paint hanging from the bar melt independently.
  const shape=()=>{
    g.beginPath(); g.moveTo(-185,-314); g.lineTo(188,-314); g.quadraticCurveTo(218,-314,215,-282);
    g.lineTo(208,-195);
    for(let i=0;i<3;i++) {
      const x=208-i*68,y=-147+36*sin(t*4+i*4);
      g.bezierCurveTo(x-25,-194,x-1,y,x-30,y); g.bezierCurveTo(x-56,y,x-31,-195,x-68,-195);
    }
    g.lineTo(-64,-195);g.lineTo(-72,-94);g.bezierCurveTo(198,-204,347,70,178,248);
    for(let j=0;j<5;j++) {
      const x=178-68*j, y=255+53*sin((j+.5)*.64), h=y+62+49*sin(t*4+j*2);
      g.bezierCurveTo(x-24,y,x-4,h,x-32,h);g.bezierCurveTo(x-63,h,x-40,y,x-68,244+46*sin((j+1)*.64));
    }
    g.quadraticCurveTo(-240,211,-243,116);g.lineTo(-73,95);
    g.bezierCurveTo(-36,238,141,148,63,38);g.quadraticCurveTo(9,-24,-81,32);
    g.lineTo(-215,9); g.closePath();
  };
  g.save(); g.translate(198+31*sin(3*t),35+35*cos(t*3)); g.rotate(.11+.13*sin(t*3));
  shape(); g.strokeStyle='#ffdc50'; g.lineWidth=19; g.stroke(); g.fillStyle='#040409'; g.fill();
  for(let i=0;i<2;i++) {
    dot(g,77+i*68,-253,27,paper,null,0,31-24*Math.max(0,sin(t*4))**18);
    dot(g,67+i*68,-253,11,ink);
  }
  g.restore();
  g.save(); g.translate(-121+43*sin(t*3),16+22*sin(5*t)); g.rotate(-.11+.095*cos(t*3));
  g.scale(1.09,1+.04*sin(t*4));
  const paint=g.createLinearGradient(-150,-330,170,338);
  for(let i=0;i<=12;i++) paint.addColorStop(i/12,hue(310+i*38+t*96,59));
  shape(); g.strokeStyle=ink; g.lineWidth=44; g.stroke(); g.strokeStyle=paper; g.lineWidth=21; g.stroke();
  g.fillStyle=paint; g.fill(); g.strokeStyle='#22055f66'; g.lineWidth=10; g.stroke();
  path(g,[[-165,-210],[-158,-280],[91,-280]],null,'#ffffffca',15);
  g.beginPath(); g.arc(5,97,181,-1.23,-.33); g.stroke();
  K.star(g,-147,-265,58); K.star(g,171,87,41); g.restore();
  ant(g,t,385,534,327+22*cos(4*t),.1,true);
  text(g,'NUMBERS ARE',0,-547,135,paper,945,29);
  text(g,'SHADOWS',0,-405,173,'#ffec47',952,31);
};
