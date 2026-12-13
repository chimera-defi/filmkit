(() => {
  const F=FILM,K=KIT,{ink,paper,text}=K;
  const cards=['#ffaf20','#62e4da','#bda2ff','#ff7654','#a6f660','#ff9fca','#54d3ff','#fed335','#74e9ba','#ffa452','#beff46'];
  FK.shot({id:'film',assets:['ant'],draw(g,T){
    g.save(); g.lineJoin=g.lineCap='round';
    if(T>=F.end) { K.credits(g,T-F.end); g.restore(); return; }
    const i=Math.floor(T/6), sh=F.shots[i], w=T-sh.s, twin=w>=F.turn;
    const t=twin?w-F.turn:w, color=cards[i];
    if(twin) {
      K.bg(g);
      for(const [a,d,c] of [[0,18,'#030307'],[11,0,paper],[0,0,color]]) {
        g.beginPath(); g.roundRect(65-a+d,95-a+d,950+a*2,780+a*2,29+a); g.fillStyle=c; g.fill();
      }
      const lines=sh.cap.split('|'), px=lines.some(s=>s.length>30)?60:73;
      lines.forEach((s,j)=>text(g,s,540,1015+j*96,px,j?color:paper));
      for(let n=0;n<11;n++) K.dot(g,140+80*n,1226,n===i?13:6,n<=i?color:'#6e717e');
      g.translate(540,485);
      const scale=.79+.012*t-.05*Math.exp(-t*14)*Math.cos(18*t);
      g.scale(scale,scale);
    } else {
      K.trip(g,t,i); g.translate(540,700);
    }
    SCENES[sh.id](g,t,K,twin);
    g.restore();
  }});
})();
