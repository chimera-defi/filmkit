// End-card emblem: the lantern, drawn as a dot lattice that fills in from the top, then shimmers (ascii-art technique, see docs/IMAGE.md).
(() => {
  const A = FK.ascii('lantern.map.txt');
  FK.shot({ id: 'mark', assets: [], draw(g, t) {
    g.fillStyle = 'rgb(14,12,20)'; g.fillRect(0, 0, FK.W, FK.H);
    A.draw(g, t, { u: FK.ease.inOut(FK.clamp(t / 1.4)), loop: 3.5, x: 0, y: 10, w: FK.W, h: 330 });
  } });
})();
