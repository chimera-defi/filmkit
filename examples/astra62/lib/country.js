// Gouache landscape. Cloud bodies come from an irregular density field, mountain facets follow the ridge.
// Overscan leaves room for the separate sky, village, railway and bank camera moves.
window.World=(()=>{
 const {shape,line,poly,rect,xy,grad,ellipse:E,plate,fb,mix,ramp}=P;
 const W=2432,H=1240, left=-256,top=-80, horizon=610;
 function skyCanvas(dusk){
   return plate('sky'+dusk,W,H,g=>{
     const k=.48,w=Math.ceil(W*k),h=Math.ceil(H*k),c=FK.mk(w,h),b=c.getContext('2d'),im=b.createImageData(w,h),pix=im.data,r=FK.rand(355);
     const stops=dusk?[[53,63,112],[146,122,162],[245,167,151],[255,217,160]]:[[32,114,177],[94,178,218],[177,221,233],[239,242,219]];
     const masses=[[.02,.16,.22,.21],[.16,.22,.16,.09],[.83,.21,.23,.095],[.76,.12,.12,.11],[.87,.08,.105,.15],[1.0,.03,.13,.09],[.52,.40,.22,.035],[.38,.29,.12,.04],[.18,.38,.16,.027]];
     for(let j=0;j<h;j++){const v=j/h,lev=Math.min(2.999,Math.max(0,v*5.25)),base=mix(stops[Math.floor(lev)],stops[Math.floor(lev)+1],lev%1);
       for(let i=0;i<w;i++){const u=i/w,x=i/k+left,y=j/k+top;
         const n=fb(x/129,y/103,16), sm=fb(x/38,y/30,93);let dens=-2;
         for(const [cx,cy,rx,ry] of masses){const dx=(u-cx)/rx,dy=(v-cy)/ry;dens=Math.max(dens,1-dx*dx-dy*dy);}
         dens+=1.54*n+.58*sm+.23*Math.sin(u*48+v*22);
         const a=ramp(dens,-.095,.13)*.96, light=FK.clamp(.57+(n+.23*sm)*1.37+.29*Math.cos(v*44+u*9)+.23*dens);
         const cloud=dusk?mix([133,111,155],[255,204,177],light):mix([161,185,208],[255,254,232],light);
         let col=mix(base,cloud,a);
         if(dusk){const d=Math.hypot((x-690)/1.13,y-475);col=mix(col,[255,215,155],.40*Math.exp(-d/180));col=mix(col,[255,233,176],.93*(1-ramp(d,48,53)));}
         const grain=(r()-.5)*3+sm*2;
         const o=4*(j*w+i);pix[o]=col[0]+grain;pix[o+1]=col[1]+grain;pix[o+2]=col[2]+grain;pix[o+3]=255;
       }}b.putImageData(im,0,0);g.drawImage(c,0,0,W,H);
   });
 }
 function ridge(x,i){
   const crest=(center,width,amplitude)=>amplitude*Math.exp(-(((x-center)/width)**2));
   const detail=(i===0?39:28)*fb(x/128,.71,56+i)+17*fb(x/49,1.3,714+i);
   if(i===0)return 567-crest(1650,490,236)-crest(-128,440,113)-crest(970,192,69)+23*Math.sin(x/86)+detail;
   if(i===1)return 579-crest(1530,461,128)-crest(-82,334,92)+13*Math.cos(x/162)+detail;
   return 599-crest(1810,566,103)-crest(13,461,70)+12*Math.cos(x/207)+detail*.85;
 }
 function shoreCanvas(dusk){
  return plate('coast'+dusk,W,H,g=>{g.translate(-left,-top);
    const r=FK.rand(3432),hillCols=dusk?['#aa90a6','#897d9a','#696d86']:['#9cbcc9','#80a8ac','#58968d'];
    for(let i=0;i<3;i++){let p=new Path2D();p.moveTo(left,660);
      for(let x=left;x<2200;x+=4)p.lineTo(x,ridge(x,i));p.lineTo(2200,660);p.closePath();shape(g,p,hillCols[i]);g.save();g.clip(p);
      for(let j=0;j<82;j++){
        const x=left+j*32+4*r(),Y=ridge(x,i),z=18+r()*54;
        poly(g,[[x,Y-2],[x+z*.44,Y+z*.65],[x+z*.74,Y+z*.89],[x+z*1.14,Y+z*1.5],[x+z*.71,Y+z*1.27],[x+z*.14,Y+z*.87],[x+z*.20,Y+z*.63]],
             dusk?'#55547e42':['#779bb84d','#537f8940','#377d743b'][i]);
      }
      for(let j=0;j<680;j++){let x=r()*2510-290,y=ridge(x,i)+r()*105;
        const w=12+r()*89;poly(g,[[x,y],[x+w*.15,y-4],[x+w,y+15+r()*19],[x+w*.46,y+11]],dusk?(j%2?'#f4bdd019':'#423d7019'):(j%2?'#c9e6c52d':'#3e777b22'));}
      g.restore();
    }
    const water=dusk?['#e3acb0','#bc96ad','#8589a7','#555e88']:['#a9d8d8','#72bbca','#469eaf','#267d95'];
    rect(g,left,horizon,W,650,grad(g,0,600,0,1120,...water));
    for(let j=0;j<6100;j++){
      const v=r()**1.4,y=horizon+v*565,x=left+r()*W,w=(2+r()**3*97)*(.23+v);
      const sun=dusk&&Math.abs(x-690)<(31+v*175)*(.4+r());
      E(g,x,y,w,Math.max(.55,v*2.2*r()),sun?'#ffdeaaab':(dusk?(j%5?'#edd0c13b':'#504f8336'):(j%5?'#e1f4dd4d':'#407f9c45')),(r()-.5)*.045);
    }
    if(dusk){
      for(let j=0;j<950;j++){const v=r()**1.3,dy=v*525,X=690+(r()+r()+r()-1.5)*(36+v*116);
        E(g,X,611+dy,1+r()**2*(10+v*22),.55+r()*1.5,r()>.36?'#ffd69b78':'#ffe6b395',(r()-.5)*.045);}
    }
    for(let j=0;j<250;j++){let x=r()*2400-240, y=horizon-5-r()*26,s=.16+r()*.34;
      if(Math.cos(x/260)>.22)house(g,x,y,s,Math.floor(r()*6),dusk);}
    // Cypress trees punctuate the low waterfront, separating roof groups and distant boat landings.
    for(let j=0;j<280;j++){let x=left+r()*W;if(Math.sin(x*.019)>.02)E(g,x,horizon-11,1+r()*2,4+r()*8,dusk?'#73738b':'#638f86');}
    for(const [x,y,s] of [[292,671,.54],[1292,644,.26],[1665,726,.74],[847,657,.34]]){
      xy(g,x,y,s,g=>{line(g,'M0 -59 L0 0','#677e85',2);poly(g,[[-3,-58],[-4,-3],[-38,-5]],dusk?'#f0cad0':'#fffbe4');
        poly(g,[[3,-45],[27,-5],[4,-2]],dusk?'#c9afba':'#d6e5dc');shape(g,'M-41 0 Q-10 5 31 0 L23 7 -31 8Z','#586a78');});
    }
  });
 }
 function house(g,x,y,s,i,dusk=false){
   xy(g,x,y,s,g=>{
     const a=dusk?['#d5a99f','#c4a4b3','#e5bba4']:['#e6d8b8','#efe1bc','#dbcab3','#f3e7c9'];
     const tiles=dusk?['#866e89','#956e78','#6b748b']:['#ae7661','#829798','#bb856f','#697f84'];
     const w=32+i%3*9,h=27+(i%4)*5, side=16;
     rect(g,0,-h,w,h,a[i%a.length]);poly(g,[[w,-h],[w+side,-h-9],[w+side,-6],[w,0]],dusk?'#a78e9c':'#aab5a6');
     rect(g,w-7,-h-21,4,14,'#968c81');poly(g,[[-4,-h+1],[4,-h-14],[w+5,-h-14],[w+2,-h+1]],tiles[i%tiles.length]);
     poly(g,[[w+2,-h+1],[w+5,-h-14],[w+side+3,-h-8]],'#7d8582');
     for(let j=0;j<w;j+=5)line(g,`M${j-3} ${-h} l7 -12`,dusk?'#d1a5a13b':'#ead5b054',.8);
     for(let k=4;k<w-2;k+=9){rect(g,k,-h+5,4,7,dusk&&k%2?'#f7d591':'#719496');rect(g,k,-10,5,7,'#879594');}
   });
 }
 function sky(g,dusk=false){g.drawImage(skyCanvas(dusk),left,top);}
 function coast(g,dusk=false){g.drawImage(shoreCanvas(dusk),left,top);}
 function town(g,dusk=false){
   const c=plate('town'+dusk,W,500,b=>{b.translate(256,-245);
     const r=FK.rand(553), forest=dusk?['#5d6076','#737489','#908494','#ad949c']:['#386d63','#51846b','#76a176','#a0b481'];
     const hill=x=>555-112*Math.cos(x/353-.32)-70*Math.sin(x/601+.80)+29*fb(x/130,.6,662);
     const low=x=>Math.min(626,hill(x));
     const land=new Path2D();land.moveTo(left,657);
     for(let x=left;x<2200;x+=4)land.lineTo(x,low(x)+fb(x/13,0,345)*4);
     land.lineTo(2200,657);land.closePath();
     Slope();
     function Slope(){
      shape(b,land,grad(b,0,370,0,671,dusk?'#838195':'#79a38e',dusk?'#7b7687':'#6f9171',dusk?'#a9969a':'#a7af8b'));
      b.save();b.clip(land);
      for(let j=0;j<3200;j++){let x=r()*W+left,y=low(x)+r()*233,ww=3+r()**2*43;
       ellipseBrush(x,y,ww,1+r()*6,j%4?forest[2]+'70':forest[0]+'69');}
      b.restore();
      function ellipseBrush(x,y,w,h,c){E(b,x,y,w,h,c,.13+.2*Math.sin(x/270));}
     }
     function grove(x,y,k,j){
        const c=forest;for(let i=0;i<5;i++){const X=x+(r()-.5)*17*k,Y=y+(r()-.5)*6*k;
          const rr=(4+r()*7)*k;E(b,X,Y,rr*.8,rr,c[(j+i)%2]);E(b,X-rr*.19,Y-rr*.36,rr*.68,rr*.66,c[2+(i%2)]);}
     }
     // Houses follow contour lanes, separated by orchard terraces, stone retaining walls and cypress windbreaks.
     for(let row=0;row<4;row++){
       const h=x=>Math.min(647,low(x)+17+(649-low(x))*row/4);
       const lane=new Path2D();for(let x=left;x<2200;x+=9){const y=h(x)+4;if(x===left)lane.moveTo(x,y);else lane.lineTo(x,y);}
       shape(b,lane,null,dusk?'#ceaaa4':'#d6c6a9',3+row*.7);
       let x=left-10;
       while(x<2195){const y=h(x),sc=(.44+r()*.36)*(1+.12*row);
         if(r()<.53 && (Math.sin(x/89+row*2)>.1 || row===3)){
          house(b,x,y,sc,Math.floor(r()*12),dusk);x+=sc*49+r()*26;
         }else{
          if(r()<.35){E(b,x,y-9,3.8,12+r()*12,forest[0]);E(b,x-1,y-12,2.1,10,forest[1]);}
          else grove(x,y-4,sc*1.35,Math.floor(r()*6));x+=12+r()*15;
         }
       }
     }
     tower(b,1480,594,1.08,dusk);
     for(let j=0;j<100;j++){let x=left+j*24;grove(x,647+3*Math.sin(x/180),.55+r()*.45,j);}
     rect(b,left,653,W,3,dusk?'#b9a2a3':'#d8cbb1');rect(b,left,656,W,4,dusk?'#706d83':'#819693');
   });g.drawImage(c,-256,245);
 }
 function tower(g,x,y,s,dusk){xy(g,x,y,s,b=>{
   const stone=dusk?'#d8b2ad':'#f1e2bb',shade=dusk?'#a38c9c':'#afbbb0';
   poly(b,[[-16,-119],[17,-119],[20,0],[-19,0]],stone);poly(b,[[17,-119],[27,-125],[30,-5],[20,0]],shade);
   rect(b,-20,-107,40,5,shade);rect(b,-21,-144,43,33,stone);
   for(const a of [-14,3])shape(b,`M${a} -115 v-13 q5 -11 10 -1 v14Z`,'#63777d');
   poly(b,[[-26,-144],[1,-183],[27,-144]],dusk?'#726c85':'#71918b');line(b,'M1 -184 v-12','#777878',2);
   E(b,1,-89,8,8,'#faf0ce',0,'#a69b83',1.5);line(b,'M1 -95 v6 l4 2','#777d79',1.4);
 });}
 function bridge(g,y,dusk=false){const key='bridge'+dusk;
   const c=plate(key,2550,190,b=>{
     const stone=dusk?'#9d8592':'#bcb6a0',edge=dusk?'#d6a8a2':'#e5d6b7',shadow=dusk?'#696479':'#718988';
     // Arched viaduct, with individual cut stones around every opening.
     for(let x=-15;x<2600;x+=168){shape(b,`M${x} 23h168v131h-21v-60a63 54 0 0 0 -126 0v60h-21Z`,stone);
       line(b,`M${x+24} 150v-56a61 50 0 0 1 122 0v58`,shadow,8);
       for(let i=0;i<13;i++){let a=Math.PI+i*Math.PI/12;line(b,`M${x+84+64*Math.cos(a)} ${94+55*Math.sin(a)} l${9*Math.cos(a)} ${9*Math.sin(a)}`,'#7c898785',2);}
       for(let n=0;n<41;n++){let px=x+FK.hash(n,3)*168,py=32+FK.hash(n,6)*104;if(py>39&&px>x+17&&px<x+150)continue;rect(b,px,py,6+FK.hash(n,8)*17,1.8,shadow+'80');}
       for(let row=0;row<8;row++){const Y=44+row*12;
        for(const X of [x+3,x+150]){line(b,`M${X} ${Y} h15 m-6 0 v9`,dusk?'#655e742b':'#6d837d38',1);}
       }
       if(Math.floor((x+15)/168)%3===1){const r=FK.rand(11+x);for(let n=0;n<65;n++){
         const X=x+8+r()*22,Y=24+r()**1.7*41;E(b,X,Y,1.6+r()*3,1+r()*2,dusk?'#7b7885':'#829478',-.48);}}
       rect(b,x+1,141,20,7,edge);}
     rect(b,0,20,2550,6,shadow);rect(b,0,17,2550,5,edge);rect(b,0,13,2550,4,'#586365');
     for(let x=0;x<2550;x+=18){rect(b,x,10,9,4,'#676762');}rect(b,0,8,2550,3,'#454e56');
   });
   // Reflections break horizontally at the surface and soften away from each pier.
   g.save();g.globalAlpha=.24;
   for(let j=0;j<89;j+=2){
    const src=153-j*1.55,shift=4*Math.sin(j*.77)+2*Math.sin(j*1.76);
    if(src>3)g.drawImage(c,0,src,2550,3,-290+shift,y+144+j,2550,2.3);
   }g.restore();g.drawImage(c,-290,y-10);
 }
 function leaves(g,x,y,s,seed,colors){
   const r=FK.rand(seed);for(let k=0;k<110;k++){const a=r()*P.tau,dist=Math.sqrt(r()),px=x+Math.cos(a)*dist*s,py=y+Math.sin(a)*dist*s*.55;
    const c=colors[Math.floor(Math.min(.999,Math.max(0,.52-.45*((py-y)/(s*.55))+.40*(r()-.5)))*colors.length)];
    let rr=s*(.035+r()*.071);shape(g,`M${px-rr} ${py} q${rr*.4} ${-rr*1.6} ${rr*1.9} ${-rr*.7} q${-rr*.2} ${rr*1.25} ${-rr*1.9} ${rr*.7}Z`,c);}
 }
 function tree(g,x,y,s,seed,dusk=false){
   const r=FK.rand(seed);xy(g,x,y,s,b=>{
     const colors=dusk?['#514c68','#646078','#777386','#a38b91']:['#39695e','#51835f','#79a268','#a2bb79'];
     shape(b,'M-12 0 Q-4 -87 -12 -145 L-66 -209 -13 -164 -24 -240 -6 -183 37 -242 7 -162 77 -191 12 -142 5 -72 9 0Z',dusk?'#575368':'#6b7362');
     for(let j=0;j<14;j++){let a=r()*P.tau,xx=Math.cos(a)*74,yy=-205+Math.sin(a)*44;
       E(b,xx,yy,37+r()*29,24+r()*20,colors[1]);leaves(b,xx,yy,53+r()*8,seed*29+j,colors);}
   });
 }
 function verge(g,dusk=false){const c=plate('verge'+dusk,W,330,b=>{
   const r=FK.rand(5180),colors=dusk?['#414a63','#535b68','#67717b','#938885','#c39791']:['#315f56','#467653','#73974d','#96ae59','#c2ca78'];
   b.translate(256,0);
   let bank=x=>182+74*Math.sin(x/518+.4)+20*fb(x/45,0,242);
   const p=new Path2D();p.moveTo(left,400);for(let x=left;x<2200;x+=5)p.lineTo(x,bank(x));p.lineTo(2200,400);shape(b,p,colors[1]);
   for(let i=0;i<8900;i++){let x=left+r()*W,y=bank(x)+r()*190,h=4+r()**2*71,w=.6+r()*3;poly(b,[[x,y],[x+w*.4,y-h*.52],[x-w*2.3-r()*7,y-h],[x+w*1.1,y-h*.38],[x+w,y]],colors[i%colors.length]);}
   for(let j=0;j<171;j++){let x=left+r()*W,y=bank(x)+r()*105,h=12+r()*50;
     line(b,`M${x} ${y} q3 -18 -3 ${-h}`,colors[0],1.2);
     for(let k=0;k<5;k++)E(b,x-3+3*Math.cos(k*1.256),y-h+2*Math.sin(k*1.256),3,1.6,dusk?'#d8b7b0':j%6?'#f4eac4':'#c3b4dc',k*1.256);E(b,x-3,y-h,1.5,1.6,'#cfb26b');}
   });g.drawImage(c,left,802);
 }
 return {sky,coast,town,tower,bridge,house,tree,verge,leaves};
})();
