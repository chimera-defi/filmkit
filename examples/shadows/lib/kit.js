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
    const n=[10,8,4,8,12,6,10,8,6,9,10][id], h=291+id*57+t*36;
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
