window.Rail=(()=>{
 const {shape:S,line:L,poly,rect,ellipse:E,xy,grad,ramp,tau,plate}=P;
 function wing(g,x,y,k=1){xy(g,x,y,k,b=>{for(let s of [-1,1])xy(b,0,0,s,c=>{L(c,'M3 -1 Q10 0 17 -5 M4 2 Q11 3 14 0 M4 5 l6 0','#ebd6a0',1.5);},0,1);E(b,0,1,3.8,3.8,null,0,'#efdaa2',1.6);});}
 function side(dark,dusk){return plate('carside'+dark+dusk,384,146,g=>{
   const upper=dark?'#8f9284':dusk?'#e1c4a4':'#f6dfae',lower=dark?'#7e3e3a':dusk?'#a9534c':'#b9493c';
   rect(g,0,19,384,101,upper);rect(g,0,77,384,47,grad(g,0,77,0,128,lower,dark?'#553c3f':'#93413c'));rect(g,0,80,384,2,'#e7b779');rect(g,0,10,384,10,dark?'#525961':'#929c98');rect(g,0,18,384,3,'#616d6d');
   rect(g,0,122,384,7,'#52595b');rect(g,8,129,367,7,'#434951');
   for(let j=0;j<10;j++){let x=10+j*37;
     rect(g,x,32,28,34,'#776f60');rect(g,x+2,34,24,29,grad(g,x,34,x+24,63,dusk?'#ffdb98':'#829ea1',dark?'#67767a':'#496c76'));
     if(j%3){E(g,x+14,51,4,5,dusk?'#9b795a':'#536a70');S(g,`M${x+6} 63 Q${x+10} 47 ${x+18} 55 L${x+22} 63Z`,'#566a69');}
     poly(g,[[x+2,34],[x+14,34],[x+5,61],[x+2,61]],'#e3f2d941');rect(g,x,51,28,1.3,upper);
     if(j===0||j===5||j===9){L(g,`M${x-4} 26 v93 h34 v-93Z`,'#716c5e',1.5);rect(g,x+23,73,3,7,'#dbca9f');}
   }
   for(const x of [51,84,301,335]){E(g,x,133,12,11,'#3f4850');E(g,x,133,5,5,'#707a77');}
   L(g,'M1 22 H380 M0 120 H382','#e0c397',1.15);wing(g,146,101,.73);
   g.fillStyle='#e3cb96';g.font='9px serif';g.fillText('07',216,105);
 });}
 function front(dark,dusk){return plate('carfront'+dark+dusk,106,146,g=>{
   const c=dark?'#aaa695':dusk?'#e6c6a9':'#f8e4ba',red=dark?'#88463f':'#ae473c';
   S(g,'M5 123 L4 35 Q5 14 24 11 Q53 5 83 11 Q100 14 101 34 L102 118 Q84 131 15 129Z',c,'#4e585c',1.8);
   S(g,'M3 32 Q4 9 23 7 Q51 0 83 9 Q99 12 103 29 Q55 18 3 32Z',dark?'#4b5155':'#82918e','#525d61',1.6);
   S(g,'M4 78 Q49 84 101 75 L102 118 Q89 131 10 126Z',grad(g,0,78,100,124,red,dark?'#633c39':'#943d37'));
   for(let x of [13,59]){S(g,`M${x} 39 q14 -6 33 -4 l0 30 q-15 3 -33 1Z`,'#586e76','#696e65',2.4);poly(g,[[x+2,40],[x+17,37],[x+7,63],[x+2,64]],'#a4c4bf');
     L(g,`M${x+8} 64 l17 -16`,'#404e54',1.8);}
   rect(g,34,19,39,11,'#3e4d50');L(g,'M40 23 h8 m3 0 h7 m4 0 h5 M42 26 h23','#f2d9a3',1.3);
   L(g,'M8 80 Q50 85 98 77','#e1b172',2.2);wing(g,53,97,.77);
   for(let x of [17,90]){E(g,x,93,7.3,7.3,'#67716c');E(g,x,93,5.3,5.3,dark||dusk?'#ffe9a4':'#ece9c9');E(g,x-1,91.6,2.2,2.2,'#fff6d5');}
   S(g,'M7 122 Q51 130 101 119 L98 130 15 136Z','#4a5155');rect(g,43,130,16,8,'#383f46');E(g,16,133,6,9,'#3a4147');E(g,90,130,6,10,'#3a4147');
 });}
 function pantograph(g,x,y,s,dark=false){
   xy(g,x,y,s,b=>{const c=dark?'#292d35':'#495557';L(b,'M-24 0 L6 -15 -10 -34 22 -17 -3 0 M-22 -35 L-1 -35',c,3.3);L(b,'M-29 1 h41',c,4);});
 }
 function wire(g,y,s,dusk=false){
   const contact=y-124*s,sep=900*s,c=dusk?'#5c596b':'#627875';
   L(g,`M-370 ${contact} H2290`,c,Math.max(1,s*1.6));
   for(let x=-272;x<2350;x+=sep){let Y=contact-20*s;
    L(g,`M${x} ${y+2} v${-151*s} M${x} ${Y-5*s} h${36*s} l${-31*s} ${15*s}`,c,Math.max(1.3,s*3));
    L(g,`M${x} ${Y} Q${x+sep*.5} ${contact+5*s} ${x+sep} ${Y}`,c+'b3',Math.max(.75,s*1.15));
    for(let i=1;i<4;i++){const u=i/4;L(g,`M${x+sep*u} ${Y+50*s*u*(1-u)} V${contact}`,c+'a6',.8);}
   }
 }
 function train(g,x,y,s,dusk=false){
   xy(g,x,y,s,b=>{
     for(let j=1;j>=0;j--){let a=-310-j*304;
      b.drawImage(side(false,dusk),a,-105,300,105);if(j)rect(b,a+299,-79,9,65,'#536062');
      L(b,`M${a+4} -98 l17 -5 h272`,'#c1c6b8',1.6);}
     xy(b,-12,-105,1,c=>{c.transform(1,-.068,0,1,0,0);c.drawImage(front(false,dusk),0,0,54,104);});
     pantograph(b,-210,-97,.77);rect(b,-103,-102,31,5,'#7c8884');
   });
 }
 function tunnelBG(){return plate('vault',1920,1080,g=>{
   rect(g,0,0,1920,1080,grad(g,0,70,0,1080,'#45414d','#5f5557','#3a414c'));
   const vx=1170,vy=464; const proj=(x,y,z)=>[vx+x*784/z,vy-y*784/z];
   const arch=(a,z)=>proj(5.2*Math.cos(a),1.6+4.4*Math.sin(a),z);
   const stones=['#645c60','#575861','#716566','#635c60','#6e6261','#615c62'];
   let r=FK.rand(115);
   // Each brick course lies on the same barrel vault as the mouth.
   for(let row=0;row<38;row++){const z=.92*1.155**row,Z=z*1.159;
    for(let i=0;i<19;i++){const a=Math.max(0,(i-(row%2)*.5)*Math.PI/18),A=Math.min(Math.PI,(i+1-(row%2)*.5)*Math.PI/18);if(a>=Math.PI)continue;
     poly(g,[arch(a,z),arch(A,z),arch(A,Z),arch(a,Z)],stones[Math.floor(r()*stones.length)],'#40424b',Math.max(.7,3.2/z));}
    for(let side of [-1,1])for(let i=0;i<4;i++){let y=-1.95+i*.91;
      poly(g,[proj(side*5.2,y,z),proj(side*5.2,y+.91,z),proj(side*5.2,y+.91,Z),proj(side*5.2,y,Z)],stones[Math.floor(r()*stones.length)],'#454650',Math.max(.7,3/z));}
   }
   const z=34,pts=[proj(-5.2,-1.95,z),proj(5.2,-1.95,z)];
   for(let i=0;i<=40;i++)pts.push(arch(i*Math.PI/40,z));
   poly(g,pts,grad(g,0,314,0,512,'#a8d1d1','#f9edc3','#9fb0a0'));
   poly(g,[[0,1080],proj(-5.2,-1.95,z),proj(5.2,-1.95,z),[1920,1080]],'#555054');
   for(let i=0;i<98;i++){let za=1.1+i*.36;if(za>34)break;
    poly(g,[proj(-4.4,-1.94,za),proj(-.81,-1.94,za),proj(-.81,-1.94,za+.11),proj(-4.4,-1.94,za+.11)],'#393f45');}
   for(let rx of [-3.67,-1.56]){poly(g,[proj(rx,-1.9,.8),proj(rx,-1.9,34),proj(rx+.07,-1.9,34),proj(rx+.07,-1.9,.8)],'#a5a39a');}
   for(let s of [-1,1]){for(let z of [3.7,7.6,14.4,25]){const [x,y]=proj(s*5.1,.65,z),k=7/z;
    xy(g,x,y,k,b=>{rect(b,-9,-18,18,32,'#3e464e');rect(b,-5,-14,10,21,'#e3bf86');L(b,'M-7 -4 h14','#766451',1.6);});}}
   const dust=FK.rand(9134);
   for(let i=0;i<16900;i++){
     const x=dust()*1920,y=dust()*1080,fac=Math.min(1.5,Math.hypot((x-1170)*.8,y-464)/530);
     if((x-1170)**2/130**2+(y-427)**2/109**2<1.20)continue;
     E(g,x,y,fac*(1+dust()**2*10),fac*(.5+dust()*2.2),i%3?'#ac9b8f1c':'#242d3e2e',-.12);
   }
   for(let i=0;i<8;i++){const z=3+i*2.9;
     L(g,`M${proj(-5.18,-.21,z)} L${proj(-5.18,-.21,z+2.9)}`,'#333b46',1+8/z);}
   L(g,'M0 166 Q570 186 1166 342','#373d45',3);
 });}
 function inTunnel(g,t,u){
   g.drawImage(tunnelBG(),0,0);const vx=1170,vy=464,f=784,z=33.5-30.8*u;
   const pr=(x,y,d)=>[vx+x*f/d,vy-y*f/d],X=-2.62,Y=-1.9,w=1.36,h=3.45;
   const drawCar=(za,zb,isHead)=>{
    // A projective side is sampled in narrow vertical strips along the rail.
    const texture=side(true,false),N=90;
    for(let j=N-1;j>=0;j--){const a=j/N,b=(j+1)/N,da=za+(zb-za)*a,db=za+(zb-za)*b;
      // The camera is to the right of the train; the near side runs along +X.
      const [x,y]=pr(X+w,Y+h,da),[xx,yy]=pr(X+w,Y+h,db),bottom=pr(X+w,Y,da)[1];
      if(Math.abs(xx-x)>.01)g.drawImage(texture,(1-b)*384,0,384/N,146,Math.min(x,xx),Math.min(y,yy),Math.abs(xx-x)+.65,bottom-y);
    }
    const tl=pr(X-w,Y+h,za),br=pr(X+w,Y,za);g.drawImage(front(true,false),tl[0],tl[1],br[0]-tl[0],br[1]-tl[1]);
    if(isHead){const [x,y]=pr(X,Y+h-.12,za+1.6);pantograph(g,x,y,(f/(za+1.6))*.022,true);}
   };
   drawCar(z+10.3,z+20.4,false);drawCar(z,z+10,true);
 }
 function portal(g){
   const b=plate('portal',800,700,c=>{
    // Left-facing opening cut into the wooded headland. The dark recess is behind the moving cars.
    S(c,'M25 645 L30 330 Q52 205 173 190 Q336 151 400 56 L811 -50 811 700Z','#788f79');
    const r=FK.rand(199);for(let i=0;i<31;i++){const x=112+r()*720,y=253-x*.25+r()*90;World.leaves(c,x,y,58+r()*75,411+i,['#426e5d','#58805f','#779867','#a6b981']);}
    S(c,'M53 619 L57 392 Q65 274 176 274 Q261 278 288 361 L358 633Z','#b3ad94','#77867b',2);
    S(c,'M83 621 L85 395 Q92 307 174 306 Q234 310 252 379 L263 621Z','#414b4c');
    for(let a=0;a<Math.PI;a+=Math.PI/16){const x=171+99*Math.cos(a),y=389-101*Math.sin(a);
     L(c,`M${x} ${y} l${15*Math.cos(a)} ${-17*Math.sin(a)}`,'#7f8a7a',2);}
    L(c,'M83 619 V396 Q88 310 170 306 Q232 307 252 378','#d9cdb0',8);
   });g.drawImage(b,1300,78);
 }
 return {train,wire,pantograph,inTunnel,portal,wing};
})();
