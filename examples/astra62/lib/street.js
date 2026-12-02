window.Street=(()=>{
 const {shape:S,line:L,poly,rect,ellipse:E,xy,grad,ramp,tau,plate}=P;
 function flagstone(g,mode){
  return plate('path'+mode,2632,565,b=>{
   const r=FK.rand(926);b.translate(356,-535);const bg=mode==='dusk'?'#ad8e91':'#dfcda9';
   const upper=x=>mode==='ride'?624+172*Math.exp(-Math.pow((x-1100)/590,2))+10*Math.sin(x/240):mode==='dusk'?902:730+8*Math.sin(x/210);
   const lower=x=>upper(x)+95+227*Math.exp(-Math.pow((x-1040)/690,2));
   if(mode==='ride'){
      const m=new Path2D();m.moveTo(-370,1104);for(let x=-370;x<2300;x+=8)m.lineTo(x,628+7*Math.sin(x/140));m.lineTo(2300,1104);m.closePath();
      S(b,m,grad(b,0,622,0,1100,'#a9b980','#819e61','#678a54'));b.save();b.clip(m);
      for(let i=0;i<11500;i++){let x=r()*2680-375,y=623+r()*488;
        if(y>upper(x)+2&&y<lower(x)-2)continue;
        let z=.25+(y-620)/480,h=(1+r()*12)*z;
        const c=['#73955e','#92aa6b','#b4c37e','#638c5a','#c7c987'][i%5];
        L(b,`M${x} ${y} q3 ${-.4*h} ${6*z} ${-h}`,c,.6+z*r()*1.7);}
      b.restore();
   }
   const p=new Path2D();p.moveTo(-365,upper(-365));for(let x=-365;x<2300;x+=8)p.lineTo(x,upper(x));
   if(mode==='ride'){for(let x=2300;x>=-365;x-=8)p.lineTo(x,lower(x));}else{p.lineTo(2300,1110);p.lineTo(-365,1110);}p.closePath();
   S(b,p,bg);b.save();b.clip(p);
   for(let j=0;j<6200;j++){let x=r()*2650-365,y=565+r()*560,z=(y-520)/580;
    E(b,x,y,(1+r()**3*17)*z,(.5+r()*1.8)*z,j%3?'#fff5ce4c':'#887d7045',-.04);}
   for(let i=0;i<32;i++){let x=r()*2900-550,y=upper(x)+12+r()*315;L(b,`M${x} ${y} q59 -12 138 -9 l55 -5`,'#8e907633',1.8);}
   if(mode==='ride'){
     for(let q of [.39,.71]){let rut=new Path2D();for(let x=-351;x<2310;x+=8){let y=upper(x)+(lower(x)-upper(x))*q+5*Math.sin(x/214);if(x===-351)rut.moveTo(x,y);else rut.lineTo(x,y);}
      S(b,rut,null,'#f1dfb95c',q===.39?8:6);}
   }else if(mode==='street'){
     for(let row=0;row<9;row++){let y=742+row*row*5.2;
      L(b,`M-365 ${y} Q820 ${y-15} 2340 ${y+6}`,'#8f8e7963',1.25);
      for(let col=0;col<39;col++){let x=-420+col*(64+row*6)+(row%2)*37;
       L(b,`M${x} ${y-1} l${-7+row*.9} ${7+row*9}`,'#9b968044',1.2);}
     }
   }
   b.restore();
   for(let i=0;i<2800;i++){let x=r()*2660-362,y=upper(x)+r()*3,h=1+r()**2*14;
     L(b,`M${x} ${y} l${3+r()*7} ${-h}`,mode==='dusk'?'#74787b':['#6e905e','#9ba968','#9cac70'][i%3],1.3);}
  });
 }
 function ground(g,mode){g.drawImage(flagstone(g,mode),-356,535);}
 function houses(g){const c=plate('streetfront',2790,710,b=>{b.translate(390,-63);
    const r=FK.rand(246);
    function villa(x,y,w,h,body,roof,seed){
      const dep=w*.26;
      poly(b,[[x,y-h],[x+w,y-h+5],[x+w,y],[x,y+3]],body);
      poly(b,[[x+w,y-h+5],[x+w+dep,y-h-25],[x+w+dep,y-14],[x+w,y]],'#a4a89b');
      // Plaster marks, cast eaves, terracotta pantiles and shaded shutters.
      rect(b,x,y-h+4,w,14,'#536f753b');for(let j=0;j<420;j++){const px=x+r()*w,py=y-h+r()*h;
        E(b,px,py,1+r()*4,1+r()*2,j%2?'#8a8a7920':'#f9edc63d');}
      const rw=w+19,ry=y-h;
      poly(b,[[x-11,ry],[x+22,ry-51],[x+w+19,ry-46],[x+w+6,ry+5]],roof);
      poly(b,[[x+w+6,ry+5],[x+w+19,ry-46],[x+w+dep+8,ry-25]],'#778281');
      for(let j=0;j<rw;j+=8)L(b,`M${x-10+j} ${ry-1+j*.018} l29 -48`,'#f3d9ac56',2);
      for(let j=0;j<3;j++)L(b,`M${x+17-j*8} ${ry-42+j*14} l${w+10} 5`,'#605e664d',1.6);
      rect(b,x+35,ry-80,14,34,'#c7b79c');rect(b,x+30,ry-82,24,7,'#8e897b');
      for(let k=0;k<Math.floor(w/54);k++){let X=x+19+55*k,Y=ry+29;rect(b,X-2,Y-2,30,44,'#c0ab8e');rect(b,X,Y,26,38,'#496773');
       poly(b,[[X,Y],[X+21,Y],[X+6,Y+28],[X,Y+30]],'#90b3b3');rect(b,X+12,Y,2,38,'#d7cdb5');rect(b,X,Y+19,26,2,'#d7cdb5');
       for(let s of [-1,1]){let xx=s<0?X-8:X+27;rect(b,xx,Y+1,7,37,'#678781');for(let n=0;n<6;n++)rect(b,xx,Y+3+n*5,7,1,'#91a39a');}
       rect(b,X-4,Y+38,34,5,'#b4ac96');}
      if(h>110){const Y=y-66;rect(b,x+18,Y,w-40,65,'#81958e');for(let k=0;k<w-45;k+=38){
        rect(b,x+23+k,Y+4,29,53,'#587780');poly(b,[[x+23+k,Y+5],[x+45+k,Y+5],[x+24+k,Y+45]],'#8ea7a4');}
        poly(b,[[x+5,Y-15],[x+w-7,Y-14],[x+w+2,Y+6],[x-8,Y+5]],seed%2?'#7b9d8c':'#c8af94');
        for(let k=0;k<w;k+=21)poly(b,[[x+7+k,Y-14],[x+17+k,Y-14],[x+12+k,Y+5],[x+k,Y+5]],'#eee0bb77');
        rect(b,x-8,Y+5,w+10,4,'#596f70');}
    }
    // Continuous land under every foundation, with gardens filling the spaces between houses.
    S(b,'M-410 595 Q-85 546 277 590 Q567 615 835 603 Q1184 605 1501 575 Q1847 545 2450 560 L2450 759 -410 759Z','#a0af8c');
    for(let i=0;i<420;i++){let x=r()*2840-410,y=612+r()*94;E(b,x,y,8+r()*21,3+r()*8,['#829c7b','#9bac85','#bac09b'][i%3]);}
    for(let i=0;i<47;i++){let x=i*61-409;World.tree(b,x,643+(i%4)*4,.16+r()*.21,165+i);}
    const group=[[-320,710,204,185],[-90,697,208,206],[150,680,150,132],[364,659,105,143],[532,639,94,105],[733,627,62,81],[1030,620,92,91],[1190,652,115,128],[1388,680,153,154],[1600,699,191,202],[1814,713,215,179],[2055,737,226,252]];
    group.forEach(([x,y,w,h],i)=>villa(x,y,w,h,['#ead8b2','#ebdcc0','#c9c7af','#d8c7ae'][i%4],['#aa7462','#b9856c','#74908c'][i%3],i));
    for(let i=0;i<15;i++){let x=160+i*159;if(i%4!==2)World.tree(b,x,688,.29+.3*r(),78+i);}
    // Quay wall and textured cream coping.
    rect(b,-390,714,2790,49,'#b8b59b');for(let j=0;j<950;j++){let x=r()*2790-390,y=715+r()*47;rect(b,x,y,r()*19+3,1+r()*3,j%2?'#d1c9aa':'#a7a78e');}
    rect(b,-390,709,2790,6,'#e1d7b4');L(b,'M-390 758 H2400','#8c9686',3);
    for(let x=-150;x<2340;x+=340){rect(b,x,388,6,317,'#657c77');L(b,`M${x-14} 400 h34`,'#61706d',4);
      L(b,`M${x} 393 Q${x+180} 459 ${x+340} 393 M${x} 401 Q${x+159} 463 ${x+340} 401`,'#626c705e',1.5);}
  });g.drawImage(c,-390,63);}
 function wisteria(g,x,y,s,seed){
   const c=plate('wisteria'+seed,650,475,b=>{
    const r=FK.rand(seed);
    S(b,'M-10 42 C151 85 289 43 390 4 Q443 -4 520 -10 L424 16 Q240 93 98 77 L-9 68Z','#696758');
    for(let i=0;i<52;i++){let X=r()*562,Y=45-30*Math.sin(X/243), len=(36+r()**1.5*119)*(1-X/1200);
      L(b,`M${X} ${Y-5} q12 42 0 ${len}`,'#788068',1.5);
      const n=9+Math.floor(len/3.6);for(let j=0;j<n;j++){let v=j/n,dx=(r()-.5)*(1-v)*29,dy=v*len;
        E(b,X+dx,Y+dy,2+(1-v)*5.2,3+(1-v)*7.4,['#807898','#a195b6','#b6a8c9','#cdc2de','#d4cce1'][Math.floor(r()*5)],(r()-.5)*1.3);}
    }
    for(let i=0;i<68;i++){let X=r()*644,Y=-23+r()*76-32*Math.sin((X+50)/250);World.leaves(b,X,Y,29+r()*22,seed+i,['#426e60','#608463','#88a46e','#adb97d']);}
   });xy(g,x,y,s,b=>b.drawImage(c,0,0));}
 function lamppost(g,x,y,s,dusk){xy(g,x,y,s,b=>{
   rect(b,-3,-146,6,146,'#536767');S(b,'M-8 0 v-9 l4 -8 h8 l4 8 v9Z','#536767');
   S(b,'M-13 -172 L12 -172 8 -149 -8 -149Z',dusk?'#ffde9e':'#f2e7c2','#5e6f69',2);
   S(b,'M-16 -173 l15 -13 17 13Z','#586b68');L(b,'M0 -186 v-4 M0 -172 v22','#66716b',2);
 });}
 return {ground,houses,wisteria,lamppost};
})();
