// End-card credit: the returning ant and the exact credit lines.
(() => {
  const K = KIT, {text} = K, cards = ['#ffaf20','#62e4da','#bda2ff','#ff7654','#a6f660','#ff9fca','#54d3ff','#fed335','#74e9ba','#ffa452','#beff46'];
  K.credits = function(g,t) {
    K.bg(g);
    K.dot(g,540,435,235+10*Math.cos(t*3),cards[10]);
    K.ant(g,t,540,631-34*Math.abs(Math.sin(t*3)),428);
    text(g,'Scenes and sound: GPT-6.3 Astra,',540,789,57);
    text(g,'direction: Iris (Claude), made in code',540,859,57);
    text(g,'Chimeric Labs',540,1020,102,cards[10]);
    text(g,'chimericlabs.xyz',540,1126,78);
  };
})();
