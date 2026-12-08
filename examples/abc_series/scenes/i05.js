(() => { window.SCENES = window.SCENES || {};
  window.SCENES.i05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    const cols = [C.sky, C.mustard, C.coral, C.green], sz = [230, 170, 125, 92];
    let x = 250, y = 860;
    for (let i = 0; i < 4; i++) { const p = P(.2 + i * .55, .7 + i * .55, 'outBack'); const s = sz[i], yc = y - s * .55;
      if (p > .01) { g.save(); g.translate(x + s * .4, yc); g.scale(p, p); K.note(g, 0, 0, s * .95, s * .95, cols[i], { lw: 6, id: 690 + i }); K.txt(g, '2', 0, s * .3, s * .8, C.ink); g.restore(); }
      y -= s * 1.05; x += s * .75; }
    const ar = P(2.5, 3.2, 'out3'); K.arrow(g, 880, 330 + bob, 930, 90, 12, C.ink, ar, 696, { amp: 1.5 });
    K.txt(g, '. . .', 930, 80, 80, C.ink, { a: P(3, 3.5) });
    const lp = P(3.3, 3.9, 'outBack'); if (lp > .01) K.tag(g, 'giant constant', 540, 935, 560, 90, C.orange, 62, { sc: lp, rot: -.02, id: 697 });
  };
})();
