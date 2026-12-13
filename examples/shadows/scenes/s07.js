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
