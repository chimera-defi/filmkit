// Foreground botanical studies. Shape, branching habit and light direction are shared within a species.
window.Banks=(()=>{
 const {shape:S,line:L,poly,rect,ellipse:E,xy,grad,ramp,tau,plate}=P;
 function canopy(dusk){
   return plate('alder canopy'+dusk,857,575,g=>{
     const r=FK.rand(526), colors=dusk?['#3e455d','#525469','#696478','#877588','#ac8c95']:
         ['#245957','#376e5d','#52835f','#84a263','#b0bc7a'];
     function leaf(x,y,l,a,clr){
       xy(g,x,y,1,b=>{S(b,`M0 0 Q${l*.15} ${-l*.31} ${l} ${-l*.13} Q${l*.55} ${l*.31} 0 0Z`,clr);
         if(l>16)L(b,`M0 0 q${l*.51} ${-l*.04} ${l*.86} ${-l*.10}`,'#d7cf9f43',.8);},a);
     }
     function cluster(x,y,s){
       // Coherent underpainting with lobed contours; short, dry over-strokes collect on the upper-left planes.
       for(let j=0;j<20;j++){const a=r()*tau,rad=Math.sqrt(r()),X=x+Math.cos(a)*rad*s*.87,Y=y+Math.sin(a)*rad*s*.59;
         const rr=(.14+r()*.24)*s;E(g,X,Y,rr*.98,rr*.69,colors[1+(j%3===0?1:0)],-.23);}
       for(let j=0;j<185;j++){let a=r()*tau,rad=Math.sqrt(r()),X=Math.cos(a)*s*rad,Y=Math.sin(a)*s*.63*rad;
         const tone=Math.max(0,Math.min(4,Math.floor(2.24-.66*X/s-Y/s*2.7+.85*(r()-.5)+FK.noise(X/28,Y/18,901))));
         leaf(x+X,y+Y,(3+r()**1.5*15)*Math.min(1.25,s/43),.2+Math.sin(a+.8)*.72+.65*(r()-.5),colors[tone]);
       }
     }
     const twig=(x,y,len,a,w,level)=>{
       const end=[x+len*Math.cos(a),y+len*Math.sin(a)],bend=(r()-.5)*.24;
       const mid=[x+.47*len*Math.cos(a+bend),y+.47*len*Math.sin(a+bend)];
       const p=new Path2D();p.moveTo(x,y+w*.5);p.quadraticCurveTo(mid[0],mid[1]+w*.32,end[0],end[1]+w*.16);
       p.lineTo(end[0],end[1]-w*.16);p.quadraticCurveTo(mid[0],mid[1]-w*.24,x,y-w*.5);p.closePath();
       S(g,p,dusk?'#504d5b':'#596453');L(g,`M${x} ${y-w*.21} Q${mid} ${end}`,dusk?'#a18a854d':'#b4ac7977',Math.max(1,w*.12));
       if(level<=0){cluster(end[0],end[1],24+r()*30);return;}
       twig(...end,len*(.57+r()*.21),a-.24-r()*.47,w*.54,level-1);
       twig(...end,len*(.52+r()*.26),a+.27+r()*.58,w*.52,level-1);
       if(level<3)cluster(mid[0],mid[1],21+r()*25);
     };
     twig(-54,-16,206,.46,27,4);twig(26,-29,230,.16,17,3);twig(-62,88,172,.92,18,3);
   });
 }
 function herb(dusk){
   return plate('lakeside herbs'+dusk,660,460,b=>{
     const r=FK.rand(615),leaf=dusk?'#64717b':'#588461',dark=dusk?'#525765':'#416d58',lit=dusk?'#ad9290':'#9daf71';
     function spray(x,y,s,ph){
       xy(b,x,y,s,c=>{
        const pts=[];
        for(let i=0;i<8;i++){const u=i/7;pts.push([ph*u*u*55,-u*146]);}
        let d=new Path2D();d.moveTo(0,0);for(let p of pts)d.lineTo(...p);S(c,d,null,dark,2);
        for(let j=1;j<7;j++){const dir=j%2?1:-1,[x,y]=pts[j];const l=30-(j-3)**2*1.7;
          S(c,`M${x} ${y} q${dir*l*.66} -2 ${dir*l} ${-l*.85} q${-dir*l*.68} 0 ${-dir*l} ${l*.85}Z`,j%2?leaf:lit);
          L(c,`M${x} ${y} l${dir*l*.75} ${-l*.6}`,'#9dac7e',.7);}
        const [xx,yy]=pts[7];
        for(let j=0;j<8;j++){const a=-Math.PI*.88+j*.32,dx=Math.cos(a)*(10+r()*11),dy=-9-r()*11;
         L(c,`M${xx} ${yy+4} l${dx} ${dy}`,dark,.85);
         for(let k=0;k<4;k++)E(c,xx+dx+2*Math.cos(k*1.57),yy+4+dy+2*Math.sin(k*1.57),2.7,1.8,dusk?'#d9b2b1':'#f6eccb',k*1.57);}
       },ph*.12);
     }
     for(let j=0;j<79;j++)spray(r()*694-19,453+r()*105,.45+r()**1.2*1.53,r()*2-1);
   });
 }
 function reeds(g,t){const c=plate('companion reeds',450,660,b=>{
   const r=FK.rand(155);for(let i=0;i<31;i++){
     let x=30+r()*402,y=665,l=161+r()**1.3*421,tx=x+(x-200)*.27-65*r(),ty=y-l,ww=1+r()*3.2;
     S(b,`M${x-ww} ${y} Q${x-12} ${y-l*.47} ${tx} ${ty} Q${x+4} ${y-l*.40} ${x+ww} ${y}Z`,['#396c5d','#5c8864','#86a16d','#b0ba7a'][i%4]);
     if(i%6===0){xy(b,tx,ty,1,c=>{for(let j=0;j<22;j++){let a=r()*2-1,q=r();
      E(c,a*(1-q)*9,-26*q,2+r()*2,4+r()*4,'#a4a675',a*.7);}},-.23);}
   }
 });xy(g,-211+5*Math.sin(t*1.9),610,.76,b=>b.drawImage(c,0,0));xy(g,2052+6*Math.sin(t*1.4),681,-.66,b=>b.drawImage(c,0,0),0,.66);}
 return {canopy,herb,reeds};
})();
