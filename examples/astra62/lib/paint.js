// Local drawing vocabulary. Paths use a shared warm ink, with a second, finer weight for surface detail.
window.Film = {};
window.P = (() => {
  const tau=Math.PI*2, cache=new Map(), paths=new Map();
  function path(d){let p=paths.get(d); if(!p){p=new Path2D(d); if(paths.size<3000)paths.set(d,p);}return p;}
  function shape(g,d,fill,stroke,width=1.5){
    const p=typeof d==='string'?path(d):d; g.lineJoin='round';g.lineCap='round';
    if(fill){g.fillStyle=fill;g.fill(p);}if(stroke){g.strokeStyle=stroke;g.lineWidth=width;g.stroke(p);}
  }
  function line(g,d,c,w=1.5){shape(g,d,null,c,w);}
  function poly(g,pts,c,ink,w){let d=new Path2D();d.moveTo(...pts[0]);pts.slice(1).forEach(p=>d.lineTo(...p));d.closePath();shape(g,d,c,ink,w);}
  function ellipse(g,x,y,rx,ry,c,rot=0,ink=null,w=1){
    if(ry<=0||rx<=0)return;g.beginPath();g.ellipse(x,y,rx,ry,rot,0,tau);
    if(c){g.fillStyle=c;g.fill();}if(ink){g.strokeStyle=ink;g.lineWidth=w;g.stroke();}
  }
  function rect(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h);}
  function xy(g,x,y,s,fn,rot=0,sy=s){g.save();FK.place(g,x,y,{sx:s,sy,rot});fn(g);g.restore();}
  function grad(g,x,y,X,Y,...cs){const a=g.createLinearGradient(x,y,X,Y);cs.forEach((v,i)=>Array.isArray(v)?a.addColorStop(...v):a.addColorStop(i/(cs.length-1),v));return a;}
  function plate(key,w,h,draw){if(!cache.has(key)){const c=FK.mk(w,h);draw(c.getContext('2d'));cache.set(key,c);}return cache.get(key);}
  function mix(a,b,f){return a.map((v,i)=>v+(b[i]-v)*f);}
  function fb(x,y,seed){return FK.noise(x,y,seed)*.54+FK.noise(x*2.08,y*2.08,seed+7)*.27+FK.noise(x*4.3,y*4.3,seed+13)*.13+FK.noise(x*9,y*9,seed+1)*.06;}
  function tex(g){
    const c=plate('paper',256,256,b=>{const a=b.createImageData(256,256),r=FK.rand(901);
      for(let i=0;i<a.data.length;i+=4){const color=r()<.5?55:249;a.data.set([color,color,color,2+r()*7],i);}b.putImageData(a,0,0);});
    g.fillStyle=g.createPattern(c,'repeat');g.fillRect(0,0,1920,1080);
  }
  const ramp=(t,a,b)=>{let q=FK.clamp((t-a)/(b-a));return q*q*(3-2*q);};
  return {tau,shape,line,poly,ellipse,rect,xy,grad,plate,mix,fb,tex,ramp,r:FK.hash};
})();
