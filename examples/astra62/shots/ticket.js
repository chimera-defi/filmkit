(() => {
  // At the meeting of masonry and water the bank breaks into shale shelves and grass.
  // This piece sits in front of the bottom of the portal, below the car floor.
  function abutment(){
    return P.plate('eastern abutment',725,434,b=>{
      const r=FK.rand(6408);
      const points=[[0,244],[21,226],[83,222],[113,194],[155,187],[193,139],[209,109],[217,57],
        [233,44],[252,45],[265,42],[293,40],[342,39],[378,42],[407,49],[488,47],[551,28],[620,17],[725,9],
        [725,361],[680,355],[649,338],[603,338],[566,329],[518,324],[475,304],[445,302],[389,280],
        [336,284],[301,268],[252,268],[225,253],[186,259],[145,248],[117,251],[82,245],[53,248]];
      const mask=new Path2D();mask.moveTo(...points[0]);points.slice(1).forEach(p=>mask.lineTo(...p));mask.closePath();
      P.shape(b,mask,P.grad(b,0,50,65,344,'#859782','#9ea48a','#9b9e8d','#8a9488'));
      b.save();b.clip(mask);
      for(let j=0;j<320;j++){
        const x=r()*750-10,y=30+r()*318,w=5+r()**2*53,h=3+r()**2*27;
        P.poly(b,[[x,y],[x+w*.43,y-h*.51],[x+w,y-h*.23],[x+w*.65,y+h*.35],[x+w*.16,y+h*.31]],['#819185','#9ca58f','#b4b49b','#8b9986','#a8ac94','#7f9181'][j%6]);
      }
      for(let j=0;j<3200;j++){let x=r()*745,y=18+r()*349;
        P.ellipse(b,x,y,1+r()**2*5,.7+r()*2,j%2?'#c3c0a463':'#758c786b',-.22);}
      for(let j=0;j<31;j++){const x=118+r()*613;let y=79+r()*194;
        if(j%3)World.leaves(b,x,y,12+r()*31,653+j,['#67859b00','#66836a','#7f976f','#9cad7d']);
      }
      b.restore();
      b.save();b.globalCompositeOperation='destination-out';
      P.rect(b,360,0,365,136,P.grad(b,0,2,0,133,'#000000ff','#000000aa','#00000000'));b.restore();
      const last=points.slice(18);
      const sh=new Path2D();sh.moveTo(...last[0]);last.slice(1).forEach(v=>sh.lineTo(...v));P.shape(b,sh,null,'#c7c7ae',2.2);
      for(let i=0;i<200;i++){const j=Math.floor(r()*(last.length-1)),u=r(),a=last[j],z=last[j+1];
       const x=FK.lerp(a[0],z[0],u),y=FK.lerp(a[1],z[1],u)+2+r()**2*34;
       P.ellipse(b,x,y,r()*11+2,.5+r()*1.3,i%3?'#7fa7a257':'#d7e1c98c');}
    });
  }
  FK.shot({id:'ticket',assets:[],draw(g,t,u){
    Film.ticket(g,t,u);
    g.save();
    const blur=19*(1-P.ramp(t,1.94,2.4));
    if(blur>.2)g.filter='blur('+blur*FK.scale+'px)';
    g.drawImage(abutment(),1160,556,795,434);g.restore();
  }});
})();
