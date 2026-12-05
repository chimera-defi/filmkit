// Credits-card lantern: the endmark dot lattice, 500 px wide, filling from the top then shimmering.
(() => {
  const A = FK.ascii('lantern.map.txt');
  FK.shot({ id: 'mark', assets: [], draw(g, t) {
    g.fillStyle = 'rgb(14,12,20)'; g.fillRect(0, 0, FK.W, FK.H);
    A.draw(g, t, { u: FK.ease.inOut(FK.clamp(t / 1.4)), loop: 3.5, x: 150, y: 295, w: 660, h: 760 });
  } });
})();
