window.FILM = {"shots": [{"id": "s01", "s": 0, "e": 6, "cap": "5 is a point on a line.|What if the line is a shadow?"}, {"id": "s02", "s": 6, "e": 12, "cap": "A shadow can hide|a whole dimension."}, {"id": "s03", "s": 12, "e": 18, "cap": "i\u00b2 = \u22121. For integers a, b,|a + bi forms a grid."}, {"id": "s04", "s": 18, "e": 24, "cap": "5 and 13 split here.|3 and 7 stay prime."}, {"id": "s05", "s": 24, "e": 30, "cap": "Sums of two squares?|Yes for 5 and 13. No for 3 or 7."}, {"id": "s06", "s": 30, "e": 36, "cap": "This manifold looks|flat up close."}, {"id": "s07", "s": 36, "e": 42, "cap": "Penrose tiles from a 5D grid:|cut, then project."}, {"id": "s08", "s": 42, "e": 48, "cap": "He tried a fifth dimension|to link gravity and light."}, {"id": "s09", "s": 48, "e": 54, "cap": "Complex points form a torus.|Now keep only real points."}, {"id": "s10", "s": 54, "e": 60, "cap": "Only two integer points:|(3, 5) and (3, \u22125)."}, {"id": "s11", "s": 60, "e": 66, "cap": "Each curve has only|finitely many integer points."}, {"id": "s12", "s": 66, "e": 72, "cap": "Average integer points|per curve \u00b7 Alpoge, 2014"}, {"id": "s13", "s": 72, "e": 78, "cap": "One number on a line.|A whole grid of clues."}], "bpm": 120, "dur": 81, "end": 78, "turn": 3.5, "part": 1};

// Coordinates in each scene are relative to its focal point. The twin reuses the geometry.
(() => {
  const tau = 2*Math.PI, {sin, cos} = Math, ink = '#100928', paper = '#fff7de';
  const hue = (h,l=59) => `hsl(${h} 100% ${l}%)`;
  const polar = (a,r) => [cos(a)*r,sin(a)*r];
  const seq = (n,fn) => Array.from({length:n},(_,i)=>fn(i));
  function path(g,points,fill,edge,w=5) {
    g.beginPath();
    for (const p of points) g.lineTo(...p);
    if(fill) { g.closePath(); g.fillStyle=fill; g.fill(); }
    if(edge) { g.lineWidth=w; g.strokeStyle=edge; g.stroke(); }
  }
  function dot(g,x,y,r,c,edge,w=5,ry=r) {
    g.beginPath(); g.ellipse(x,y,r,ry,0,0,tau);
    if(c) { g.fillStyle=c; g.fill(); }
    if(edge) { g.strokeStyle=edge; g.lineWidth=w; g.stroke(); }
  }
  function text(g,s,x,y,size,c=paper,width=960,outline=0) {
    g.font='900 '+size+'px "Inter Display",Inter,sans-serif';
    g.textAlign='center'; g.textBaseline='alphabetic';
    const base=y+size*.36;
    if(outline) { g.lineWidth=outline; g.strokeStyle=ink; g.strokeText(s,x,base,width); }
    g.fillStyle=c; g.fillText(s,x,base,width);
  }
  function gloss(g,x,y,r,h) {
    const m=g.createRadialGradient(x-.32*r,y-.45*r,r*.03,x,y,r);
    [paper,hue(h,72),hue(h),hue(h-46,32),hue(h+55,80)].forEach((c,i)=>m.addColorStop([0,.25,.58,.9,1][i],c));
    dot(g,x,y,r,m,ink,r*.09);
    dot(g,x-r*.35,y-r*.44,r*.17,'white');
  }
  function star(g,x,y,r,c=paper) {
    path(g,seq(16,i=>{const [u,v]=polar(tau*i/16,i%2?r*.19:i%4?r*.42:r);return [x+u,y+v]}),c);
  }
  function trip(g,t,id) {
    g.save(); g.translate(540+45*sin(t*2),680+70*cos(t*2));
    const n=[10,8,4,8,12,6,10,8,6,9,10,8,10][id], h=291+id*57+t*36;
    // Scalloped interference bands and mirrored candy beads travel out of the picture.
    g.rotate(t*.19);
    for(let k=25;k>=0;k--) {
      const r=58*k+25*sin(3*t-k*.55);
      const points=seq(168,i=>{
        const a=tau*i/168;
        return polar(a,r*(1+.121*cos(n*a+.51*sin(k*.6+t*2))+.04*sin(n*2*a-3*t+k*.47)));
      });
      const l=[13,21,48,66,34,13][k%6];
      path(g,points,hue(h+k*14,l),ink,4);
    }
    for(let i=0;i<2*n;i++) {
      g.rotate(tau/(n*2)); const r=552+78*cos(2*t+i*Math.PI);
      gloss(g,r,0,32+9*sin(i+4*t),h+13*i);
      star(g,r-70,0,32+17*sin(i+t*5));
      star(g,r+130,20,51+22*cos(i-t*4));
    }
    const shade=g.createRadialGradient(0,0,120,0,0,575);
    shade.addColorStop(0,'#100528fa'); shade.addColorStop(.56,'#150437b8'); shade.addColorStop(1,'#13053800');
    dot(g,0,0,640,shade); g.restore();
  }
  let sticker,shadow,steel;
  function ant(g,t,x,y,h,rot=0,flip=false) {
    if(!sticker) {
      const im=FK.img('ant').el;
      const silhouette=c=>{
        const a=FK.mk(600,915), b=a.getContext('2d');
        b.drawImage(im,20,20); b.globalCompositeOperation='source-in'; b.fillStyle=c; b.fillRect(0,0,600,915);
        return a;
      };
      shadow=silhouette('#080517');
      sticker=FK.mk(600,915); const b=sticker.getContext('2d'), cut=silhouette(paper);
      for(let j=0;j<20;j++) b.drawImage(cut,...polar(tau*j/20,14));
      b.drawImage(im,20,20);
    }
    g.save(); g.translate(x,y); g.scale((flip?-1:1)*h/875,h/875);
    g.save(); g.transform(1,0,.24*sin(t*3),.86+.15*cos(t*4),50,15);
    g.drawImage(shadow,-300,-895); g.restore();
    g.rotate(rot+.056*sin(t*4)); g.drawImage(sticker,-300,-895); g.restore();
  }
  function bg(g) {
    if(!steel) {
      steel=FK.mk(1080,1350); const b=steel.getContext('2d');
      b.fillStyle='#1a1b20'; b.fillRect(0,0,1080,1350);
      for(let i=0;i<2300;i++) {
        b.fillStyle=i%2?'#ffffff09':'#0000001a';
        b.fillRect(1400*FK.hash(i,1)-400,1350*FK.hash(i,2),700*FK.hash(i,3),1.8);
      }
    }
    g.drawImage(steel,0,0);
  }
  window.SCENES={};
  window.KIT={tau,ink,paper,hue,polar,seq,path,dot,text,gloss,star,trip,ant,bg};
})();

(() => {
  const {tau,ink,paper,seq,dot,path,hue,gloss,text}=KIT,{cos,sin}=Math;
  function grid(g,t,flat,d=88,n=5,open=1) {
    const l=d*n;
    for(let i=-n;i<=n;i++) {
      const col=flat?'#19103165':hue(190+i*8+32*t,65), w=i===0?8:2.5;
      if(open) path(g,[[i*d,-l*open],[i*d,l*open]],null,i?col:flat?ink:paper,w);
      if(!i||open) path(g,[[-l,i*d*open],[l,i*d*open]],null,i?col:flat?ink:paper,w);
    }
    for(let i=-n;i<=n;i++) for(let j=-n;j<=n;j++)
      if(!j||open>.09) dot(g,d*i,d*j*open,flat?5:6,flat?ink:paper);
  }
  function mark(g,x,y,t,flat,i=0) {
    const r=23+4*sin(5*t-i);
    if(flat) dot(g,x,y,r,paper,ink,8);
    else gloss(g,x,y,r+6,t*65+i*24);
  }
  function title(g,s,y=-527,px=84,c=paper) { text(g,s,0,y,px,c,946,24); }
  // Parametric torus about the z axis. Rotate around x, cull back faces, sort by depth.
  function donut(g,t,flat,tilt) {
    const a=tilt??(.79+.21*sin(2*t)), b=.45*t, ca=cos(a),sa=sin(a);
    const m=48,n=24, mesh=seq(m,i=>seq(n,j=>{
      const u=tau*i/m+b,v=tau*j/n,r=302+144*cos(v), y=r*sin(u),z=144*sin(v);
      return [r*cos(u),y*ca-z*sa,y*sa+z*ca];
    }));
    const cells=[];
    for(let i=0;i<m;i++) for(let j=0;j<n;j++) {
      const u=tau*(i+.5)/m+b,v=tau*(j+.5)/n;
      const nx=cos(u)*cos(v),ny=sin(u)*cos(v)*ca-sin(v)*sa,nz=sin(u)*cos(v)*sa+sin(v)*ca;
      if(nz<-.08) continue;
      const k=(i+1)%m,l=(j+1)%n,p=[mesh[i][j],mesh[k][j],mesh[k][l],mesh[i][l]];
      const spec=Math.max(0,-nx*.38-ny*.44+nz*.81)**10;
      const c=flat?((i+j)%2?paper:'#ffdd60'):hue(i*7.5+j*3+t*70,25+31*nz+spec*36+((i+j)%2)*6);
      cells.push({p,c,z:p.reduce((s,v)=>s+v[2],0)});
    }
    for(const {p,c} of cells.sort((a,b)=>a.z-b.z)) path(g,p,c,flat?ink:'#160536ab',flat?3:2.6);
  }
  Object.assign(KIT,{grid,mark,title,donut});
})();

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
  if(!flat) { g.save(); g.globalAlpha=1-FK.prog(t,2.52,2.92); title(g,'A 4D cube’s shadow'); g.restore(); }
  if(flat) t+=3.5;
  g.save();
  if(!flat) {
    const lift=FK.prog(t,2.77,3.47,'inOut3');
    g.translate(0,-215*lift); g.scale(1-.26*lift,1-.26*lift);
  }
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
  g.restore();
  if(!flat) K.ant(g,t,-357,530,274,-.12);
};

SCENES.s03=(g,t,K,flat)=>{
  const {grid,text,ink,paper,mark,path}=K;
  const p=flat?1:FK.prog(t,.35,1.82,'inOut3'), d=103;
  if(!flat) K.title(g,'Gaussian integers');
  grid(g,t,flat,d,4,p);
  const c=flat?ink:'#ffef32';
  path(g,[[0,0],[2*d,0],[2*d,-3*d*p]],null,c,12);
  mark(g,2*d,-3*d*p,t,flat);
  text(g,p>.95?'2 + 3i':'2',2*d,-3*d*p-69,68,c,290,flat?0:18);
  if(p>.95) text(g,'i',-44,-d,65,c,100,flat?0:15);
  if(!flat) text(g,'Add a direction.',0,517,77,paper,946,18);
  if(!flat) K.ant(g,t,-248,1-2*p*d,216);
};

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
  if(flat) K.text(g,n===5?'5 = 1² + 2²':'13 = 2² + 3²',0,382,76,ink);
  else K.text(g,'12 grid points',0,488,76,paper,900,20);
};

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

// Dual of a regular de Bruijn pentagrid. A crossing fixes two coordinates of a Z^5 cell.
// Ceil the other three, then project its four adjacent cells along the five unit directions.
(() => {
  const {tau,seq,polar,path,ink,paper,hue}=KIT, v=seq(5,i=>polar(i*tau/5,1));
  const shift=[.133,-.287,.351,-.089,-.108], tiles=[];
  for(let i=0;i<5;i++) for(let j=0;j<i;j++) {
    const [a,b]=v[i],[c,d]=v[j],det=a*d-b*c;
    for(let m=-7;m<=7;m++) for(let n=-7;n<=7;n++) {
      const r=m-shift[i],s=n-shift[j], x=(r*d-b*s)/det,y=(a*s-r*c)/det;
      const k=v.map(([u,w],l)=>l===i?m:l===j?n:Math.ceil(u*x+w*y+shift[l]));
      const [X,Y]=[0,1].map(q=>k.reduce((acc,h,l)=>acc+h*v[l][q],0));
      if(Math.hypot(X,Y)<9) tiles.push({p:[[X,Y],[X+a,Y+b],[X+a+c,Y+b+d],[X+c,Y+d]],i,j,thick:Math.abs(det)>.8});
    }
  }
  SCENES.s07=(g,t,K,flat)=>{
    const p=flat?1:FK.prog(t,.34,1.64,'inOut3');
    if(!flat) K.title(g,'Five directions',-529,103);
    g.save();
    const radius=flat?414:463;
    K.dot(g,0,0,radius,ink,paper,13); g.clip();
    g.rotate(.14*t); const size=flat?126+8*t:83+22*t;
    if(!flat) for(let i=0;i<5;i++) {
      g.save(); g.rotate(tau*i/5);
      for(let m=-7;m<=7;m++) {
        const x=(m-shift[i])*size;
        path(g,[[x,-600],[x,600]],null,hue(i*72+t*42),5);
      }
      g.restore();
    }
    g.scale(size,size);
    if(p) for(const {p:poly,i,j,thick} of tiles) {
      const [x,y]=poly[0];
      if(Math.hypot(x,y)>p*8) continue;
      const fill=flat?(thick?paper:'#ff6a22'):hue(i*39+j*72+t*62,thick?56:75);
      path(g,poly,fill,ink,.05);
      if(!flat) path(g,[poly[0],poly[1],poly[2]],null,'#ffffff8c',.025);
    }
    g.restore();
    if(!flat) K.text(g,t<1.7?'Cut and project':'Like quasicrystals',0,507,75,paper,920,20);
  };
})();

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

SCENES.s09=(g,t,K,flat)=>{
  if(flat) {
    g.save();g.translate(0,-94);g.scale(.74,.74);K.donut(g,t+3.5,true);g.restore();
    K.text(g,'y² = x³ − 2',0,232,85,K.ink);
    K.text(g,'plus the point at infinity',0,354,63,K.ink);
  } else {
    K.title(g,'An elliptic curve',-520,98);
    K.donut(g,t,false);
    K.text(g,'y² = x³ − 2',0,494,95,K.paper,940,21);
  }
};
SCENES.s10=(g,t,K,flat)=>{
  const {grid,ink,paper,mark,path,text}=K;
  if(!flat) {
    // Soft plate behind the title so background sparkles cannot touch the minus sign.
    g.save(); g.translate(0,-520); g.scale(1,.3);
    const m=g.createRadialGradient(0,0,0,0,0,440);
    m.addColorStop(0,'#100528f5'); m.addColorStop(.72,'#100528e6'); m.addColorStop(1,'#10052800');
    K.dot(g,0,0,440,m); g.restore();
    K.title(g,'y² = x³ − 2',-520,102);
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
  if(!flat) text(g,'Same curve, real points',0,479,75,paper,946,20);
};

SCENES.s11=(g,t,K,flat)=>{
  const {text,ink,paper,grid,path,mark,seq}=K;
  if(flat) {
    text(g,'Siegel · 1929',0,-115,106,ink);
    text(g,'One elliptic',0,54,112,ink);
    text(g,'curve at a time',0,194,112,ink);
    return;
  }
  const b=t<1.75?1:2,d=74;
  let count=0;
  grid(g,t,false,d,5);
  path(g,seq(301,i=>{
    const y=i/30-5;
    return [Math.cbrt(y*y-b)*d,-y*d];
  }),null,'#ffec50',13);
  for(let x=-5;x<=5;x++) for(let y=-5;y<=5;y++)
    if(y*y===x*x*x+b) { mark(g,x*d,-y*d,t,false,x+y); count++; }
  K.title(g,'y² = x³ + '+b,-530,94);
  text(g,count+' integer points in view',0,477,77,paper,950,19);
};
SCENES.s12=(g,t,K,flat)=>{
  const {ink,paper,text}=K;
  if(flat) {
    text(g,'Elliptic curves by height',0,-282,78,ink,1000);
    text(g,'< 66',0,-10+9*Math.sin(3*t),359,ink);
    text(g,'as the cutoff grows',0,268,85,ink);
    return;
  }
  K.title(g,'For many curves…',-520,90);
  for(let i=0;i<3;i++) {
    if(t<i*.66) continue;
    const y=243*(i-1);
    K.dot(g,0,y,368,[paper,'#ffa452','#bdd7ff'][i],ink,14,106);
    text(g,['Count integer points','Add the counts','÷ number of curves'][i],0,y,75,ink,626);
  }
  text(g,'What’s the average?',0,477,86,paper,950,19);
};

SCENES.s13=(g,t,K,flat)=>{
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

(() => {
  const F=FILM,K=KIT,{ink,paper,text}=K;
  const cards=['#ffaf20','#62e4da','#bda2ff','#ff7654','#a6f660','#ff9fca','#54d3ff','#fed335','#74e9ba','#ffa452','#bdd7ff','#ffa452','#beff46'];
  function credits(g,t) {
    K.bg(g);
    K.dot(g,540,435,235+10*Math.cos(t*3),cards[12]);
    K.ant(g,t,540,631-34*Math.abs(Math.sin(t*3)),428);
    text(g,'Numbers Are Shadows',540,816,77);
    
    text(g,'Chimeric Labs',540,992,102,cards[12]);
    text(g,'chimericlabs.xyz',540,1126,78);
  }
  FK.shot({id:'film',assets:['ant'],draw(g,T){
    g.save(); g.lineJoin=g.lineCap='round';
    if(T>=F.end) { credits(g,T-F.end); g.restore(); return; }
    const i=Math.floor(T/6), sh=F.shots[i], w=T-sh.s, twin=w>=F.turn;
    const t=twin?w-F.turn:w, color=cards[i];
    if(twin) {
      K.bg(g);
      for(const [a,d,c] of [[0,18,'#030307'],[11,0,paper],[0,0,color]]) {
        g.beginPath(); g.roundRect(65-a+d,95-a+d,950+a*2,780+a*2,29+a); g.fillStyle=c; g.fill();
      }
      const lines=sh.cap.split('|'), px=lines.some(s=>s.length>30)?60:73;
      lines.forEach((s,j)=>text(g,s,540,1015+j*96,px,j?color:paper));
      for(let n=0;n<13;n++) K.dot(g,120+70*n,1226,n===i?13:6,n<=i?color:'#6e717e');
      g.translate(540,485);
      const scale=.79+.012*t-.05*Math.exp(-t*14)*Math.cos(18*t);
      g.scale(scale,scale);
    } else {
      K.trip(g,t,i); g.translate(540,700);
    }
    SCENES[sh.id](g,t,K,twin);
    g.restore();
  }});
})();
