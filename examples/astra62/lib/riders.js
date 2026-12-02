// Character model sheets in local coordinates. Cycle pedals and knees share a crank phase.
window.Cast=(()=>{
 const {shape:S,line:L,ellipse:E,poly,rect,xy,grad,ramp,tau}=P;
 const headScale=1.07;
 const ink='#414148',skin='#f2c8a9',cheek='#e9ad92',shade='#ce9583', hair='#2d3e48',silk='#f4c643',white='#fffae6';
 function girlHead(g,t,happy=0){
   const wind=Math.sin(t*7.5), w=wind*3;
   S(g,`M-12 -40 C-56 -43 -47 -3 -72 ${8+w} Q-60 12 -52 6 Q-55 16 -75 ${19+w} Q-63 25 -45 15 Q-54 32 -72 ${34+w} Q-45 33 -34 22 C-46 39 -44 43 -49 48 Q-22 40 -16 29Z`,hair,ink,1.3);
   S(g,'M-21 7 L8 12 Q6 27 17 42 L-7 54 -26 39 Q-13 30 -21 7Z',skin,ink,1.4);
   S(g,'M-20 9 L8 12 7 28 Q-1 35 -17 34Z',shade);
   S(g,'M-33 -23 C-31 -53 10 -54 27 -29 Q33 -18 31 -6 Q31 -2 39 5 Q42 8 33 11 Q31 15 33 18 L31 19 Q33 22 29 24 C27 36 18 39 9 36 C-6 34 -19 25 -25 14 C-41 12 -43 -5 -32 -6Z',grad(g,-31,-28,32,28,'#e9bda0','#f9d5b4','#efc2a5'),ink,1.35);
   S(g,'M-32 -18 Q-10 -37 29 -21 L31 -12 Q12 -18 5 -10 Q-6 -2 -15 12 Q-20 22 -6 32 L-20 23 -28 9Z','#dda78d');
   E(g,20,12,8.5,4.2,'#eeaa9266',-.12);
   S(g,'M-49 -1 C-48 -20 -53 -34 -31 -46 Q-10 -62 12 -51 Q28 -48 32 -34 Q37 -28 38 -20 L24 -25 30 -15 Q16 -20 11 -28 Q10 -16 15 -12 Q4 -15 -3 -26 Q0 -10 -13 -2 L-10 -14 Q-27 4 -24 19 L-20 34 Q-29 31 -33 25 L-38 35 Q-46 24 -41 12 L-53 20 Q-47 8 -49 -1Z',hair,ink,1.35);
   S(g,'M-45 -23 Q-36 -45 -13 -47 Q-30 -38 -39 -16 M-20 -44 Q0 -57 17 -43 Q3 -46 -8 -40Z','#58707a');
   L(g,'M-45 -8 Q-46 -30 -27 -40 M-30 -29 Q-38 -18 -39 0 M-5 -43 Q9 -43 21 -34','#789098',.75);
   for(const d of ['M-47 -14 Q-44 -39 -23 -45','M-50 13 Q-40 8 -37 -4','M-32 19 Q-32 3 -23 -6','M-27 -34 Q-12 -49 1 -47','M18 -38 Q27 -33 32 -26','M-57 27 Q-48 24 -43 16'])
     L(g,d,'#76909b',.65);
   L(g,'M15 -15 Q23 -20 29 -16','#554743',1.8);
   if(happy>.7||Math.sin(t*1.52+.8)>.998){L(g,'M13 -2 Q21 -8 29 -4',ink,2.1);}
   else{
     S(g,'M12 -3 Q20 -12 29 -7 Q28 1 23 3 Q18 4 14 1Z','#fffbea',ink,1.1);E(g,23,-3,4.6,6,'#735949');E(g,24,-3.6,2.65,4.6,'#292f34');E(g,24.5,-6.2,1.5,1.6,'#fff6dd');
     S(g,'M10 -4 Q20 -12 30 -8 L31 -10 30 -6 Q19 -9 12 -1Z',ink);
   }
   L(g,'M32 9 Q35 9 35 7','#a57767',.8);
   L(g,happy>.4?'M18 18 Q24 24 31 16':'M23 18 Q28 19 32 16','#955d56',1.25);
   L(g,'M23 25 Q26 25 28 23','#f9dac2',1);
   for(let i=0;i<4;i++)L(g,`M${14+i*2.7} 11 l-1.6 3.5`,'#d3907d',.7);
 }
 function scarf(g,t,end=null){
   const a=Math.sin(t*6.8),b=Math.sin(t*6.8-1);
   const ex=end?end[0]:-148,ey=end?end[1]:-4+12*b;
   S(g,`M5 -4 C-29 -14 -40 ${14*a} -63 ${7+9*a} S-107 ${22+9*b} ${ex} ${ey} Q${ex+7} ${ey+13} ${ex+18} ${ey+18} L${ex+8} ${ey+23} C-109 ${28+11*b} -88 ${36+7*b} -62 ${22+8*a} S-22 2 3 12Z`,silk,'#997638',1.3);
   L(g,`M-8 1 C-44 -9 -43 ${15+9*a} -72 ${19+8*a} S-112 ${23+6*b} ${ex+15} ${ey+11}`,'#ffec91',2.2);
   S(g,'M-13 -6 Q0 -10 18 -6 L15 4 -8 14 -21 8Z','#e5ae38','#95713d',1.2);
 }
 function girltorso(g,t){
   S(g,'M-31 -223 Q-17 -235 0 -231 Q17 -232 24 -214 L26 -194 13 -188 Q9 -162 -4 -145 Q-28 -132 -55 -147 Q-45 -169 -45 -190 Q-46 -216 -31 -223Z',grad(g,-36,-221,17,-151,'#fffbe9','#f7f1dc','#dce3d6'),ink,1.6);
   S(g,'M-34 -222 Q-44 -185 -30 -184 Q-35 -172 -47 -162 L-30 -165 -13 -150 -49 -145 -55 -148 Q-44 -170 -45 -196Z','#bdcbc1');
   L(g,'M-45 -155 Q-25 -166 -11 -154 M-36 -171 Q-24 -171 -17 -163','#929d98',.95);
   S(g,'M-52 -151 Q-32 -143 -7 -151 Q5 -148 8 -136 L12 -123 -10 -110 -21 -128 -31 -113 -58 -120 Q-59 -138 -52 -151Z','#374653',ink,1.8);
   L(g,'M-52 -146 Q-30 -139 -6 -146 M-35 -137 l-4 9','#76818a',1);
 }
 function portrait(g,t,happy){
   g.save();g.scale(1/.75,1/.75);g.translate(-1,247);girltorso(g,t);
   S(g,'M7 -204 Q14 -210 22 -203 L39 -177 58 -162 54 -150 Q37 -156 25 -169 L7 -189Z',skin,ink,1.35);
   S(g,'M3 -222 Q-7 -215 -2 -201 L9 -188 Q21 -190 28 -200 L19 -216 Q14 -224 3 -222Z',white,ink,1.45);
   L(g,'M9 -192 Q20 -193 25 -201','#b3bab0',1.3);g.restore();
   girlHead(g,t,happy);xy(g,-16,33,1.21,c=>scarf(c,t));
 }
 function leg(g,foot,far=false){
   const h=[-29,-137],dx=foot[0]-h[0],dy=foot[1]-h[1],d=Math.hypot(dx,dy),a=Math.min(d/2,36.8),alt=Math.sqrt(Math.max(2,37**2-a*a));
   const k=[h[0]+dx*.5+dy/d*alt,h[1]+dy*.5-dx/d*alt], c=far?'#c29886':skin;
   const dpath=`M${h} Q${h[0]+3} ${h[1]+3} ${k} L${foot[0]-2} ${foot[1]-3}`;
   L(g,dpath,ink,14);L(g,dpath,c,11.4);L(g,`M${k[0]+2} ${k[1]} L${foot[0]-1} ${foot[1]-9}`,far?'#b3998a':'#d99e86',2.6);
   L(g,`M${foot[0]-2} ${foot[1]-11} l0 12`,far?'#cbc6b4':'#f1e9cf',10);
   xy(g,...foot,1,b=>{S(b,'M-7 -4 Q-1 -1 4 -3 L14 0 Q20 3 16 6 L-8 6Z',far?'#65594f':'#855b44',ink,1.25);L(b,'M-7 5 h22','#c7aa83',1.2);});
 }
 function bell(g,t,press){xy(g,77,-159,1,b=>{
   S(b,'M-8 2 Q-9 -8 -.5 -10 Q8 -10 9 1Z',grad(b,-7,-9,8,2,'#fff0ad','#d5a042','#a2692d'),ink,1.15);
   L(b,'M-10 2 L10 2 M0 -10 v-2',ink,1.5);L(b,'M-5 -4 Q-4 -7 -1 -7','#fff6bd',1.2);
   L(b,`M-7 2 l${-6+3*press} ${-4+3*press}`,ink,2);
   if(press>.19){b.save();b.globalAlpha=press*.85;L(b,'M-12 -10 l-3 -3 M3 -16 l1 -3 M13 -8 l4 -2','#f8eaca',1.25);b.restore();}
 });}
 function rider(g,x,y,s,t,opt={}){
  xy(g,x,y,s,b=>{
   const ph=opt.phase??(t*7), bob=.9*Math.sin(ph*2);
   for(const cx of [-83,85]){const cy=-47,r=46;
     E(b,cx,cy,r,r,null,0,'#3b4548',5.7); E(b,cx,cy,r-3,r-3,null,0,'#d3c8a3',1.5);
     for(let i=0;i<20;i++){const a=i*tau/20+ph*1.75;L(b,`M${cx} ${cy} l${(r-4)*Math.cos(a)} ${(r-4)*Math.sin(a)}`,'#6d77767f',.75);}
     E(b,cx,cy,3,3,'#645f54');}
   const foot=[-12+18*Math.cos(ph),-62+18*Math.sin(ph)],far=[-12-18*Math.cos(ph),-62-18*Math.sin(ph)];
   leg(b,far,true);
   const frame='M-83 -47 L-35 -120 -13 -62 -83 -47 M-13 -62 Q18 -82 56 -124 L85 -47 M-35 -120 L-39 -136 M56 -123 L53 -143 Q52 -151 62 -152 L77 -152';
   L(b,frame,'#53483f',6.3);L(b,frame,'#9b6447',4);L(b,'M-36 -117 Q-8 -96 54 -127','#a8704b',3.3);
   S(b,'M-52 -139 Q-45 -143 -32 -141 L-23 -139 Q-22 -135 -32 -134 L-50 -134Z','#705342',ink,1.3);
   L(b,'M-122 -60 Q-111 -97 -81 -97 Q-57 -99 -43 -77 M46 -77 Q67 -104 95 -96 Q117 -94 128 -70','#8d7863',2.7);
   L(b,'M-117 -99 L-57 -99 -81 -49','#6c6860',2.3);
   E(b,-13,-62,12,12,null,0,'#7f796a',2.1);L(b,`M${far} L${foot}`,'#6d6860',2.6);
   leg(b,foot);L(b,`M${foot[0]-5} ${foot[1]+7} h19`,'#4b4d48',2);
   xy(b,0,bob,1,c=>{
     S(c,'M13 -200 L28 -190 40 -175 64 -163 Q71 -165 75 -161 L79 -157 71 -155 65 -158 35 -167 16 -183Z','#d5a58d',ink,1.15);
     girltorso(c,t);
     xy(c,1,-247,.75,g=>girlHead(g,t,opt.happy||0));
     xy(c,-11,-222,.91,g=>scarf(g,t,opt.scarfEnd));
     // Forearm, palm, and thumb share the exact bell position.
     S(c,'M13 -207 Q20 -210 25 -202 L38 -179 Q53 -171 66 -160 Q72 -162 77 -157 L79 -153 Q78 -150 75 -152 L68 -153 Q66 -150 62 -155 L32 -170 Q26 -171 23 -176 L8 -196Z',skin,ink,1.2);
     S(c,'M4 -222 Q-5 -216 -2 -203 L9 -189 Q17 -188 28 -200 L19 -216 Q14 -224 4 -222Z',white,ink,1.3);
     L(c,'M8 -192 Q20 -193 25 -201','#b3bab0',1.4);
     L(c,`M65 -158 Q64 ${-168+6*(opt.press||0)} 70 ${-168+7*(opt.press||0)}`,ink,3.8);
     L(c,`M65 -158 Q64 ${-168+6*(opt.press||0)} 70 ${-168+7*(opt.press||0)}`,skin,2.6);
   });
   bell(b,t,opt.press||0);
  });
 }
 function ruff(g){
   S(g,'M-41 -45 C-76 -32 -90 -3 -117 32 Q-155 63 -211 74 L-217 239 -68 237 Q-29 187 -17 144 L-26 150 Q8 103 8 77 L14 84 26 49 26 15Z',
      grad(g,-135,120,23,49,'#b3c4c5','#dce0d4','#eeeddf'),'#718184',1.4);
   S(g,'M-67 46 Q-80 75 -118 94 L-107 93 -140 118 Q-108 107 -77 85 L-86 104 Q-57 83 -40 47Z','#c6d3ce');
   for(const d of ['M-100 106 q25 -11 42 -35','M-55 107 q15 -12 23 -28','M-131 132 q17 -6 33 -20','M-42 121 q14 -16 20 -31'])L(g,d,'#9fb5b67a',.9);
 }
 function wolfHead(g,t,lick=0,open=0){
   const fur='#f7f3df', blue='#c2d0cf', mark='#b75143';
   S(g,'M-41 -39 Q-56 -75 -51 -103 Q-34 -98 -7 -68 L23 -61 Q43 -87 52 -86 Q57 -57 46 -31 Q59 -14 70 -4 L98 9 Q108 13 106 21 Q101 29 86 31 L61 40 Q44 51 24 57 Q-1 66 -29 64 L-21 55 -55 65 -46 53 -78 57 -62 41 -88 41 -68 22 -90 25 -68 3 -77 3 Q-64 -19 -42 -33Z',fur,'#58636a',1.65);
   S(g,'M-49 -99 Q-37 -86 -17 -64 L-30 -55Z','#bdadab');S(g,'M47 -77 Q49 -53 42 -40 L26 -58Z','#d4b8ac');
   S(g,'M-65 -2 Q-44 -24 -22 -23 Q-46 -8 -47 1 L-32 -6 Q-47 12 -47 19 Q-32 15 -27 13 Q-48 38 -60 41 L-49 41 -62 52 -76 55 -65 41 -84 40 -70 25 -84 25Z',blue);
   S(g,'M-41 -39 Q-26 -45 -6 -37 L-19 -37 Q-8 -31 0 -32 Q-9 -24 -20 -25 L-12 -29 Q-26 -31 -37 -26Z','#d4ddcf');
   S(g,'M59 -1 Q73 14 95 14 L96 22 80 24 Q66 19 53 15Z','#e7e6d6');
   L(g,'M-41 -90 Q-37 -72 -29 -63 M-66 16 Q-54 1 -42 -2 M-32 49 Q-12 44 -1 36','#a6babb',.75);
   S(g,'M12 43 Q38 47 64 33 Q83 27 98 21 Q96 30 82 32 Q52 55 18 59 L4 60Z','#c6d1cd');
   S(g,'M7 -24 Q24 -40 38 -30 L42 -20 Q28 -26 14 -17Z',mark);
   S(g,'M10 5 Q29 18 54 -2 Q45 14 18 19 l-13 -3 Q17 15 21 11Z',mark);
   S(g,'M7 23 Q24 28 35 20 Q29 32 15 34 L0 33Z','#c46350');
   S(g,'M42 -30 Q49 -24 54 -12 L46 -17Z',mark);
   g.save();g.translate(0,-11);g.scale(1,1-.80*lick);g.translate(0,11);
   S(g,'M18 -11 Q30 -22 48 -13 Q40 -3 32 -4 Q23 -4 18 -11Z','#f4e3a9','#3a454a',1.6);
   E(g,35,-12,6,6.6,'#d89a39');E(g,36.5,-12,2.8,5.8,'#383a3b');E(g,37,-14.5,1.6,1.6,'#fff5cf');
   L(g,'M16 -11 Q29 -23 48 -13','#34474a',2.4);g.restore();
   S(g,'M88 7 Q99 6 107 12 Q109 18 102 23 L96 22 Q97 17 90 15Z','#38484b');
   L(g,'M96 10 q4 -1 7 2','#9aa5a0',1.6);
   S(g,`M45 30 Q66 37 97 23 Q78 ${37+open*8} 57 ${39+open*5} Q48 39 45 30Z`,'#5b5151');
   if(lick>0)S(g,`M65 36 Q${96+28*lick} ${48-12*lick} ${99+44*lick} ${31-30*lick} Q${107+46*lick} ${24-36*lick} ${108+48*lick} ${31-29*lick} Q${101+28*lick} 54 74 47 Q66 45 65 36Z`,'#df9f9b','#996e70',1.1);
   for(let j=0;j<4;j++)E(g,76+j*3,20+(j%2)*2,1,1,'#968e83');
   for(const d of ['M-65 4 q7 -9 14 -10','M-55 25 q8 -9 14 -10','M-40 42 q9 -4 18 -12','M-21 -48 q9 -7 17 -5','M-3 50 q13 3 23 -2'])L(g,d,'#9fb5b6',1);
 }
 function wolf(g,x,y,s,t,phase=t*8){
   xy(g,x,y,s,b=>{
     const h=Math.sin(phase), bounce=6*Math.cos(2*phase);
     function legs(hip,offset,hind,color){
       // The grounded paw travels backward by the camera-relative step distance, with a folded return through the air.
       const u=(phase/tau+offset)%1,stance=.43,land=u<stance;
       const q=land?u/stance:(u-stance)/(1-stance),lift=land?0:Math.sin(q*Math.PI);
       const toeX=hip+(hind?-11:8)+(land?34-68*q:-34+68*q);
       const toeY=-1-31*lift*lift,hipY=-73+bounce;
       const kneeX=(hip+toeX)*.5+(hind?20:-12)-lift*(hind?-12:6),kneeY=hipY+31-lift*4;
       const heelX=toeX-(hind?13:5)-lift*(hind?10:4),heelY=toeY-13;
       const d=`M${hip-12} ${hipY-9} Q${hip-13} ${hipY+8} ${kneeX-6} ${kneeY+4} L${heelX-4} ${heelY} L${toeX-5} ${toeY-2} Q${toeX-6} ${toeY+2} ${toeX+2} ${toeY+2} L${toeX+12} ${toeY+1} Q${toeX+14} ${toeY-5} ${toeX+4} ${toeY-7} L${heelX+4} ${heelY-2} L${kneeX+6} ${kneeY+1} Q${hip+10} ${hipY+5} ${hip+11} ${hipY-8}Z`;
       S(b,d,color,'#738185',1.25);
       L(b,`M${toeX+5} ${toeY-4} q3 0 4 3`,'#9aa7a2',.8);
     }
     legs(-60,.20,true,'#abbfc0');legs(40,.65,false,'#adbfc0');
     xy(b,0,bounce,1,c=>{
       S(c,`M-55 -95 Q-101 -111 -120 ${-132+h*10} Q-139 ${-153+h*9} -166 ${-144+h*10} Q-151 -137 -150 -128 Q-165 -135 -177 -129 Q-157 -118 -146 -106 Q-133 -78 -82 -71Z`,'#e1e4d7','#718184',1.4);
       S(c,'M-86 -82 Q-91 -108 -55 -118 Q-17 -124 11 -130 Q31 -143 63 -137 L91 -110 Q92 -87 66 -66 L69 -55 53 -60 55 -51 Q30 -48 18 -65 Q-4 -62 -32 -64 Q-66 -46 -87 -60Z','#eceddb','#66797c',1.4);
       S(c,'M-80 -69 Q-52 -65 -35 -80 Q-13 -74 12 -81 Q36 -88 51 -100 L68 -84 62 -66 Q31 -47 17 -65 Q-11 -64 -34 -65 Q-60 -48 -81 -58Z','#c1ceca');});
     legs(-65,.07,true,'#e4e6d9');legs(46,.52,false,'#f1efdf');
     xy(b,68,-121+bounce, headScale, c=>wolfHead(c,t),-.035+.055*Math.sin(phase));
   });
 }
 return {headScale,rider,portrait,girlHead,wolf,wolfHead,ruff,scarf,skin,ink};
})();
