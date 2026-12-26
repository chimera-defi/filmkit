(() => {
 const {shape:S,line:L,poly,rect,ellipse:E,xy,grad,ramp,tau,plate}=P;
 const at=n=>FK.at(n), progress=(g,t,x=960,z=1)=>FK.camera(g,{x,zoom:z,t});
 function countryside(g,t,u,dusk=false,travel=150){
   const cam=progress(g,t,960+(u-.5)*travel,1.025);
   cam.layer(.14,b=>World.sky(b,dusk));cam.layer(.37,b=>World.coast(b,dusk));return cam;
 }
 function motes(g,t,num=15){for(let i=0;i<num;i++){const x=((FK.hash(i,73)*2300+26*t)%2110)-95,y=FK.hash(i,322)*930+Math.sin(t*1.6+i)*10;
   E(g,x,y,1.4+FK.hash(i,27)*2.1,1+FK.hash(i,43)*1.6,'#fff6d4a0',-.6);}}
 function stage(key,w,h,fn){const c=plate(key,w,h,()=>{}),b=c.getContext('2d');b.setTransform(1,0,0,1,0,0);b.clearRect(0,0,w,h);fn(b);return c;}
 function blurred(g,c,sigma){
   if(sigma<.24){g.drawImage(c,0,0,1920,1080);return;}
   const p=54,w=c.width,h=c.height;
   const ext=stage('blur pad '+w,w+2*p,h+2*p,b=>{
     b.drawImage(c,p,p);b.drawImage(c,0,0,w,1,p,0,w,p);b.drawImage(c,0,h-1,w,1,p,p+h,w,p);
     b.drawImage(c,0,0,1,h,0,p,p,h);b.drawImage(c,w-1,0,1,h,p+w,p,p,h);
     for(const [x,X] of [[0,0],[w-1,p+w]])for(const [y,Y] of [[0,0],[h-1,p+h]])b.drawImage(c,x,y,1,1,X,Y,p,p);
   });g.save();g.filter='blur('+sigma*(FK.scale||1)+'px)';
   g.drawImage(ext,-p*1920/w,-p*1080/h,1920*(1+2*p/w),1080*(1+2*p/h));g.restore();
 }
 function reeds(g,t){
   const c=plate('hero reed',620,1080,b=>{
    // A foxtail panicle: each awn has a separate glancing highlight.
    S(b,'M79 1085 C166 822 231 537 391 286 L396 288 C253 547 186 845 99 1085Z',grad(b,122,800,400,270,'#4e7357','#a4a46a','#b8a771'),'#627c5a',1.8);
    S(b,'M151 884 Q174 579 110 452 Q200 535 169 822Z','#608751','#527857',1.5);
    S(b,'M189 762 Q311 571 454 533 Q318 591 190 786Z','#84a160','#628760',1.4);
    L(b,'M194 755 Q305 588 433 542 M156 825 Q170 644 121 482','#c3ca8b',2.2);
    const r=FK.rand(864);xy(b,385,306,1,h=>{
      h.rotate(.54);for(let i=0;i<190;i++){const q=r(),side=i%2?1:-1,Y=-q*243,width=11+31*Math.sin(Math.PI*q)**.8,x=side*r()*width;
       L(h,`M0 ${Y+15} Q${x} ${Y+4} ${x+side*(8+13*r())} ${Y-26-r()*26}`,i%3?'#a89765':'#c5b781',1.1+r());
       E(h,x*.7,Y,3+r()*2,6+r()*5,['#baaa73','#d2c28e','#ab9565','#e2d299'][i%4],side*.55);}
    });
   });xy(g,108,32,1,b=>{b.translate(80,1080);b.rotate(.026*Math.sin(t*2.15));b.translate(-80,-1080);b.drawImage(c,0,0);
    xy(b,392,300-2*Math.sin(t*1.4),1.1,h=>{h.rotate(.57);
      for(let j=0;j<3;j++){L(h,`M-8 ${-6+j*5} l-6 -4 m21 3 l7 -3`,'#303f40',1.65);}
      E(h,0,1,11,15,'#2d4548');E(h,-1,2,9.3,12.5,'#b54738');E(h,0,-12,6,6,'#35484a');L(h,'M-1 -9 L0 14','#623f36',1.3);
      for(const [x,y] of [[-5,-3],[4,-1],[-4,6],[4,7]])E(h,x,y,1.7,2.1,'#2e3e3d');E(h,-5,-5,2.2,3.8,'#efd59c99',.25);});});
 }
 Film.reed=(g,t,u)=>{
   const focus=ramp(t,1.29,1.79),cam=progress(g,t,872+u*100,1.22-.21*u);
   const back=stage('reed BG',1280,720,b=>{b.scale(2/3,2/3);const cam=progress(b,t,905+u*100,1.13-.1*u);
    cam.layer(.1,c=>World.sky(c));cam.layer(.32,c=>World.coast(c));
    cam.layer(.58,c=>{World.bridge(c,655);Rail.wire(c,655,.46);Rail.train(c,938+342*u,655,.46);});
    cam.layer(.94,c=>World.verge(c));});
   blurred(g,back,15*(1-focus));
   const near=stage('reed FG',1280,720,b=>{b.scale(2/3,2/3);cam.layer(1.32,c=>{Banks.reeds(c,t);reeds(c,t);});});blurred(g,near,focus*6);motes(g,t,9);
 };
 const riderTrack=[[0,116,694],[.85,308,723],[1.68,680,827],[2.5,1090,975],[3.1,1410,903],[3.8,1755,776]];
 const sizeTrack=[[0,.45],[.8,.51,'inOut'],[1.6,.96,'inOut'],[2.53,1.77,'inOut'],[3.15,1.34],[3.8,.77]];
 Film.ride=(g,t,u)=>{
   const cam=countryside(g,t,u,false,178);cam.layer(.46,b=>World.town(b));
   cam.layer(.65,b=>{World.bridge(b,646);Rail.wire(b,646,.3);Rail.train(b,1110+160*u,646,.3);});
   cam.layer(.87,b=>Street.ground(b,'ride'));cam.layer(.86,b=>{Street.lamppost(b,233,657,.69,false);Street.lamppost(b,1617,684,.83,false);});
   const [x,y]=FK.spline(riderTrack,t),s=FK.keys(sizeTrack,t);FK.shadow(g,x+14,y+3,198*s,18*s,{a:.23});
   Cast.rider(g,x,y,s,t,{phase:t*8.15});cam.layer(1.3,b=>{Street.wisteria(b,-47,-30,1.3,81);b.drawImage(Banks.canopy(false),1610,-134,700,460);World.verge(b);});motes(g,t);
 };
 function ticketCard(g,t,f){
   // Fold the upper-right and lower-left corners onto the spine before the free wing opens.
   let p=ramp(f,0,.60),q=ramp(f,.23,1),X=119-63*p,Y=60-46*q;
   poly(g,[[-120,-59],[91,-60],[X,-36-15*q],[X,Y],[-99,Y],[-120,37]],'#faf3d9','#8a9797',1.4);
   g.save();g.globalAlpha=1-q;
   L(g,'M-109 -46 H76 M-109 40 H87','#a6b0a1',1.6);
   for(let i=0;i<11;i++)rect(g,66,-40+i*7,1.6,4,'#aaa99a');
   L(g,'M-88 3 H39','#75a0a4',2);for(let i=0;i<4;i++){E(g,-85+i*39,3,3.5,3.5,'#f3edcf',0,'#72949a',1.6);}
   g.fillStyle='#758b88';g.font='30px serif';g.fillText('LAKE RAILWAY',-100,-14,190);g.font='30px monospace';g.fillText('07   •   238',-99,34,190);
   Rail.wing(g,94,0,.61);g.restore();
   if(p>0){poly(g,[[91,-60],[X,-36-15*q],[91-87*p,-60+62*p]],'#d3d9cb','#9aa8a6',1);}
   if(q>0){poly(g,[[-120,-58],[-99,Y],[11*q,Y-6]],'#e3e4d4','#a5b1aa',1);}
 }
 Film.ticket=(g,t,u)=>{
   const f=ramp(t,at('fold'),at('fold')+.69),air=ramp(t,1.62,3.03),rack=ramp(t,1.94,2.4);
   const bg=stage('ticket BG',1280,720,b=>{b.scale(2/3,2/3);countryside(b,t,u,false,80);World.bridge(b,598);Rail.portal(b);
    S(b,'M1380 596 L1526 596 L1567 649 1405 663 1339 640Z','#7f8e7d');
    rect(b,1361,595,159,5,'#4e5e5b');
    b.save();b.beginPath();b.rect(-10,0,1519,1080);b.clip();Rail.wire(b,598,.89);Rail.train(b,1010+972*u,598,.89);b.restore();
    // Front lip and wooded bank hide the train after it passes the portal plane.
    const cliff=plate('cliff lip',490,560,c=>{S(c,'M7 554 V230 Q21 151 92 126 Q160 99 218 51 L490 0 V560Z','#8a9984');
      const r=FK.rand(22);for(let j=0;j<950;j++){let x=r()*490,y=r()*530;if(y<222-x*.48)continue;E(c,x,y,3+r()*9,2+r()*5,['#a5aa8b','#899c80','#769078','#b6b495'][j%4],-.45);}
      for(let j=0;j<12;j++)World.leaves(c,j*43,219-j*23,36,550+j,['#486e5c','#6c8b69','#8fa26f','#afbb82']);});
    b.drawImage(cliff,1508,177);});
   blurred(g,bg,19*(1-rack));
   xy(g,445-100*air,850+260*air,2.55,b=>{
     S(b,'M-205 96 Q-134 58 -77 11 Q-43 -17 -16 -22 Q16 -40 37 -60 Q47 -65 50 -56 Q53 -50 41 -36 L18 -11 Q48 -19 78 -35 Q91 -39 89 -29 Q85 -21 63 -7 Q75 -12 80 -6 Q83 0 64 10 Q68 16 53 24 Q26 40 -16 39 Q-43 35 -66 52 L-151 142Z','#f1c5a4','#7d665e',1.65);
     S(b,'M-142 93 Q-64 20 -29 17 Q22 22 71 -5 Q49 30 9 37 L-19 38 Q-50 37 -71 57Z','#d7a58d');
     L(b,'M-16 -4 Q2 -11 21 -10 M49 -1 l14 -7 M38 12 q14 -1 23 -6','#bd8c79',1.2);
     S(b,'M-222 92 L-136 43 Q-122 61 -103 87 L-167 150Z','#fffae5','#768684',1.6);
   },-.12);
   const x=665+890*air,y=705-416*air-102*Math.sin(air*Math.PI),s=1.86-.94*air;
   xy(g,x,y,s,b=>{let blend=ramp(f,.49,.93);if(blend<1){b.save();b.globalAlpha=1-blend;ticketCard(b,t,f);b.restore();}
     if(blend>0){b.save();b.globalAlpha=blend;Inside.paper(b,0,10,1,t,false,.35+.64*Math.cos(8*t)*air);b.restore();}},-.16-.16*Math.sin(air*3.4));
 };
 Film.tunnel=(g,t,u)=>{Rail.inTunnel(g,t,u);};
 function outsideWindow(g,t,u,dusk){
   const cam=progress(g,t,966+120*u,1.04);cam.layer(.15,b=>World.sky(b,dusk));cam.layer(.39,b=>World.coast(b,dusk));
   cam.layer(.65,b=>World.town(b,dusk));cam.layer(.86,b=>{Street.lamppost(b,1655-36*t,698,.56,dusk);});
 }
 const boyX=546,boyY=437,boyS=2.42;
 const handX=boyX+boyS*205, handY=boyY+boyS*90;
 function interior(g,t,u,dusk,mood){
   outsideWindow(g,t,u,dusk);Inside.room(g,t,u,dusk);Inside.boy(g,boyX,boyY,boyS,t,mood);Inside.sill(g,dusk);
   Inside.cap(g,1740,846,1.32);Inside.cat(g,1468,847,1.59,t);
   // Window latch and small screws catch the afternoon light.
   rect(g,1211,820,70,10,'#7d705c');rect(g,1216,817,57,6,'#d7bd85');L(g,'M1225 816 q6 -14 18 -12 h18','#806c50',5);
 }
 Film.boy=(g,t,u)=>{
   interior(g,t,u,false,1);const land=at('white_land'), q=ramp(t,0,land);
   const [x,y]=t>=land?[handX,handY]:FK.spline([[0,1710,257],[.52,1505,367],[1.15,1316,342],[1.60,1155,465],[land,handX,handY],[3.2,handX,handY]],t);
   Inside.paper(g,x,y+Math.sin(t*2.35)*.8*boyS*q,1.12,t,false,(1-q)*Math.cos(t*10)+.47,-.15*(1-q));
   motes(g,t,8);
 };
 function stamp(g,x,y,s){xy(g,x,y,s,b=>{
   S(b,'M-15 -12 Q-20 -34 -13 -50 Q-9 -63 -24 -81 Q-40 -107 -22 -121 Q0 -135 21 -121 Q36 -109 27 -92 Q8 -65 13 -48 L19 -15Z',grad(b,-26,-108,24,-95,'#bc8b61','#986747','#654b41'),'#58483e',1.55);
   L(b,'M-19 -113 Q-30 -103 -14 -84 M-8 -50 l1 24','#d6ac81',2.2);
   S(b,'M-27 -17 Q-10 -25 24 -19 L31 -11 31 -4 -32 -3 -32 -12Z','#ba995f','#716044',1.8);rect(b,-33,-5,66,6,'#544f4c');
   // Arm enters from beyond the top edge of the insert. The cuff overlaps the wrist.
   S(b,'M34 -161 Q74 -219 103 -277 L146 -356 182 -333 Q140 -249 99 -198 L63 -147Z','#e7b69a','#8e7467',1.45);
   S(b,'M79 -211 Q112 -263 143 -340 L153 -346 171 -333 Q117 -241 90 -197Z','#d4a08b');
   S(b,'M63 -201 Q104 -282 155 -368 L211 -346 110 -183 L88 -166Z','#f1eedb','#82938d',1.4);
   L(b,'M76 -189 l26 15','#b8c5bb',1.6);
   // Fingertips wrap around the turned handle.
   S(b,'M18 -165 Q-6 -153 -18 -136 Q-34 -127 -38 -106 Q-39 -92 -29 -94 Q-24 -96 -21 -108 L-14 -118 Q-12 -103 -3 -105 Q4 -108 7 -122 Q9 -111 17 -115 L28 -137 Q44 -142 54 -156 L61 -171Z','#f4c8a9','#8c7265',1.35);
   L(b,'M-22 -107 l8 -14 M-4 -113 l6 -14 M11 -119 l6 -13','#bf917d',1);
   S(b,'M31 -167 L53 -194 80 -176 64 -146Z','#f1eddb','#869790',1.5);
 });}
 Film.stamp=(g,t,u)=>{
   const bg=stage('stamp BG',960,540,b=>{b.scale(.5,.5);outsideWindow(b,t,u,false);});blurred(g,bg,23);
   Inside.sill(g,false,587);rect(g,0,691,1920,389,grad(g,0,685,0,1080,'#be906c','#9e7059'));
   const wt=at('stamp_hit'),hit=t>=wt,press=FK.keys([[0,315],[.56,316,'inOut'],[1.02,356,'in'],[wt,637],[wt+.21,637,'out'],[wt+.67,323],[3.2,286]],t);
   Inside.cap(g,1748,610,1.98);Inside.cat(g,1510,632,2.32,t);E(g,850,658,203,14,'#5e544447');
   let flap=hit?FK.keys([[wt,-.24],[wt+.2,-.24,'inOut'],[wt+.68,.99,'inOut'],[3.2,.39]],t):FK.keys([[0,.55],[1.0,.38],[wt,-.24]],t);
   Inside.paper(g,867,655,2.7,t,hit,flap,-.04);stamp(g,853,press,2.52);
 };
 Film.boy_b=(g,t,u)=>{
   g.translate(-45-76*u,-33-23*u);g.scale(1.08,1.08);
   interior(g,t,u,false,.86);const lift=at('blue_lift'),q=ramp(t,lift,1.77);
   const [x,y]=t<=lift?[652,815]:FK.spline([[0,652,815],[lift,652,815],[.79,846,676],[1.23,1282,487],[1.8,1990,260]],t);
   g.save();if(q>.5){g.beginPath();g.rect(356,106,1427,710);g.clip();}
   Inside.paper(g,x,y,1.08-.46*q,t,true,.4+.75*Math.sin((t-lift)*12)*ramp(t,lift,lift+.22),-.12*q);g.restore();
 };
 function doves(g,t,t0,dusk,count=7){
   const q=Math.max(0,t-t0);
   for(let i=0;i<count;i++){const seed=FK.hash(i,82),k=.51+seed*.8,delay=i*.066,fly=Math.max(0,q-delay),x=490+i*47+fly*(86+31*seed),y=655-6*Math.sin(i*2)-Math.min(1,fly*2)*16-fly*(60+41*seed)-12*Math.sin(fly*3+i)*Math.min(1,fly);
    xy(g,x,y,k,b=>{let f=fly>0?Math.cos(fly*10+i):.22;
     S(b,`M-9 0 Q-16 ${-3-15*f} -24 ${-8-27*f} Q-10 ${-9-24*f} 0 -4 Q6 ${-8-10*f} 11 ${-11-18*f} Q14 ${-5-8*f} 9 -2 Q14 -6 17 -4 L20 -2 14 0 Q5 8 -5 5 L-19 6Z`,dusk?'#f2d9d4':'#fffbed',dusk?'#967f92':'#8ba6a7',.9);
    },-.09);}
 }
 function splash(g,t,name,x,y,dusk=false){const start=at(name);const col=dusk?'#f9ddc9':'#f8ffed';
   FK.surf.ring(g,x,y,start,t,{r0:9,r1:103,life:1.55,lw:4.7,n:3,c:col,d:dusk?'#5c526f':'#49777c',sq:.21});
   FK.surf.crown(g,x,y,start,t,{s:.98,n:11,col:.85,life:.82,c:col,e:dusk?'#99839b':'#89abae',seed:Math.round(x)});
 }
 function lakeShot(g,t,u,dusk){
   const cam=countryside(g,t,u,dusk,dusk?175:228);cam.layer(.48,b=>{World.town(b,dusk);});
   const railY=dusk?663:660;
   cam.layer(.62,b=>{World.bridge(b,railY,dusk);Rail.wire(b,railY,dusk?.67:.63,dusk);
     for(const x of [154,652,1149,1647])Street.lamppost(b,x,railY+3,.31,dusk);
     Rail.train(b,(dusk?730:664)+(dusk?973:686)*u,railY,dusk?.67:.63,dusk);});
   cam.layer(.64,b=>{doves(b,t,at(dusk?'doves_dusk':'doves_lake'),dusk);});
   cam.layer(.72,b=>{
     if(dusk){splash(b,t,'splash_c',430,801,true);splash(b,t,'splash_d',935,827,true);splash(b,t,'splash_e',1430,841,true);}
     else{splash(b,t,'splash_a',770,840);splash(b,t,'splash_b',1242,877);}
     FK.surf.glints(b,{pt:(x,y)=>[x,y]}, {x:270,y:773,w:1340,h:166},t,{n:19,a:.57,size:4,c:dusk?'#ffdfae':'#effbe4'});});
   return cam;
 }
 Film.lake=(g,t,u)=>{const cam=lakeShot(g,t,u,false);cam.layer(1.12,b=>{World.verge(b);b.drawImage(Banks.herb(false),1385,691);});
   cam.layer(1.35,b=>{b.drawImage(Banks.canopy(false),-132,-85);});};
 function streetBG(g,t,u){
   const cam=countryside(g,t,u,false,280);cam.layer(.72,b=>Street.houses(b));cam.layer(.92,b=>Street.ground(b,'street'));
   cam.layer(.83,b=>{Street.lamppost(b,320,735,1.1,false);Street.lamppost(b,1634,725,.97,false);});return cam;
 }
 Film.window=(g,t,u)=>{
   const cam=streetBG(g,t,u),x=387+1084*u,y=910+7*Math.sin(u*3.3),s=1.12;
   FK.shadow(g,x+10,y+3,205*s,17*s,{a:.24});FK.shadow(g,x-210,y+3,201*s,20*s,{a:.19});
   Cast.wolf(g,x-245,y,s,t,(x-387)/172*tau);Cast.rider(g,x,y,s,t,{phase:t*7});
   cam.layer(1.30,b=>{const off=-70*u;rect(b,off-4,0,131,1080,grad(b,off,0,off+129,0,'#624f48','#a08262','#665d51'));rect(b,off+124,0,12,1080,'#e1c49d');
    rect(b,1868+off,0,140,1080,'#7d6757');rect(b,0,-10,1920+135,43,'#786859');rect(b,-100,988,2220,112,grad(b,0,988,0,1050,'#e4c69b','#9c7d61','#796557'));
    Street.wisteria(b,off+25,0,.77,254);});
 };
 function trackBg(g,t,u){
   const cam=countryside(g,t,u,false,360);cam.layer(.76,b=>Street.houses(b));cam.layer(.91,b=>Street.ground(b,'street'));
 }
 Film.bell=(g,t,u)=>{
   const bg=stage('bell BG',960,540,b=>{b.scale(.5,.5);trackBg(b,t,u);});blurred(g,bg,5.6);
   const press=at('bell'),catchT=at('scarf_catch'),grab=ramp(t,catchT-.6,catchT),bob=.9*Math.sin(t*14);
   const x=1095+8*Math.sin(t*1.28),y=1500,s=4.05,ex=-148,ey=-4+12*Math.sin(t*6.8-1)*(1-grab);
   const sx=x+s*(-11+.91*ex),sy=y+s*(bob-222+.91*ey),ws=4.12;
   const wx=sx-87*ws-(1-grab)*248,wy=sy-32*ws+Math.sin(t*6)*12*(1-grab);
   Cast.rider(g,x,y,s,t,{press:Math.max(0,1-Math.abs(t-press)/.16),scarfEnd:[ex,ey],happy:grab*.6});
   xy(g,wx,wy,ws,b=>{Cast.ruff(b);Cast.wolfHead(b,t,0,1-grab);});motes(g,t,11);
 };
 Film.lick=(g,t,u)=>{
   const bg=stage('lick BG',960,540,b=>{b.scale(.5,.5);trackBg(b,t,.7+u*.3);});blurred(g,bg,12);
   const touch=at('lick'),q=FK.keys([[0,0],[touch-.15,0,'out'],[touch,1],[touch+.16,.99,'inOut'],[touch+.49,0]],t);
   const x=1350+15*q,y=528;xy(g,x,y,-5.0,b=>Cast.portrait(b,t,q>.6?1:.52),.02,5);
   xy(g,157+25*q,608,7.25,b=>{Cast.ruff(b);Cast.wolfHead(b,t,q,.5);},-.025);
   let mix=ramp(t,1.48,2.36);if(mix){g.save();g.globalAlpha=mix;const cam=countryside(g,t,u,true,25);cam.layer(.46,b=>World.town(b,true));g.restore();}
 };
 Film.duskboy=(g,t,u)=>{
   const z=1.04+.055*u;g.translate(800*(1-z),550*(1-z));g.scale(z,z);
   const land=at('wing_land'),m=FK.keys([[0,.83],[.4,.74,'inOut'],[.93,-.62],[land,-.60,'inOut'],[1.88,.65],[3,.8]],t);
   interior(g,t,u,true,m);const [x,y]=t>=land?[handX,handY]:FK.spline([[0,1594,287],[.48,1398,377],[.88,1192,477],[land,handX,handY],[3,handX,handY]],t);
   const q=ramp(t,land-.21,land);Inside.paper(g,x,y+q*Math.sin(t*2.35)*.8*boyS,1.11,t,true,.45+(1-q)*Math.cos(t*11),-.09*(1-q));
   FK.grade(g,[{c:'#edb6c1',mode:'multiply',a:.16}]);motes(g,t,7);
 };
 Film.duskwide=(g,t,u)=>{
   const z=1+.9*ramp(t,2.55,4.1);g.save();g.translate(1400*(1-z),1050*(1-z));g.scale(z,z);
   const cam=lakeShot(g,t,u,true);cam.layer(1,b=>Street.ground(b,'dusk'));
   const x=518+740*u,y=987,s=.56;
   FK.shadow(g,x,y,122,10,{a:.2});Cast.wolf(g,x-128,y,s,t,740*u/95*tau);Cast.rider(g,x,y,s,t,{press:Math.max(0,1-Math.abs(t-at('far_bell'))/.16)});
   const hand=[x+73*s,y-157*s],q=ramp(t,.28,3.70);
   const birdX=(1-q)*(790+140*u)+q*hand[0],birdY=(1-q)*593+q*hand[1]-204*Math.sin(q*Math.PI);
   Inside.paper(g,birdX,birdY,.50-.13*q,t,true,.43+(1-q)*Math.cos(t*9),-.11*(1-q));
   cam.layer(1.22,b=>{World.verge(b,true);b.drawImage(Banks.herb(true),-210,732);Street.lamppost(b,1768,945,1.08,true);});
   FK.grade(g,[{c:'#ecb9c9',mode:'multiply',a:.13}]);g.restore();
 };
 FK.afterShot=(g)=>{P.tex(g);FK.vignette(g,.08,.54,1270);};
})();
