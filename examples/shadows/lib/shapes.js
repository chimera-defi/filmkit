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
