// e18: pen number line with unlabelled ticks, 6 orange solution blobs, arrow + coral '?' tag, two white notes below (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e18 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const X0 = 70, X1 = 825, Y = 265, lp = .06 + .94 * P(0, 1.35, 'inOut3');
    K.arrow(g, X0, Y, X1, Y, 9, C.ink, lp, 11);
    const tipX = X0 + (X1 - X0) * lp;
    for (let i = 0; i < 11; i++) {
      const tx = 110 + i * 62;
      const tp = FK.clamp((tipX - tx) / 36, 0, 1);
      if (tp > .01) K.line(g, tx, Y - 18, tx, Y + 18, 6, C.ink, tp, 20 + i, { amp: 1, one: true });
    }
    const dots = [138, 204, 252, 404, 582, 706];
    dots.forEach((dx, i) => {
      const d = .35 + i * .22, s = P(d, d + .35, 'outBack');
      if (s <= .01) return;
      const dy = Math.sin(t * 2.4 + i * 1.1) * 2.5;
      g.save(); g.translate(dx, Y + dy); g.scale(s, s);
      K.blob(g, 0, 0, 21, C.orange, { id: 40 + i, lw: 5 });
      g.restore();
    });
    const qp = P(1.3, 1.85, 'outBack'), qbob = Math.sin(t * 3.0) * 6;
    if (qp > .01) K.tag(g, '?', 925, Y + qbob, 140, 165, C.coral, 115, { sc: qp, rot: .04, id: 60 });
    const n1 = P(2.05, 2.6, 'outBack');
    if (n1 > .01) {
      g.save(); g.translate(540, 555); g.rotate(-.012); g.scale(n1, n1);
      K.note(g, 0, 0, 790, 200, C.white, { lw: 7, id: 61 });
      K.hl(g, 0, 44, 470, 68, C.mustard, P(2.55, 3.0, 'out3'), .65);
      K.txt(g, 'finitely many,', 0, -14, 60, C.ink);
      K.txt(g, 'but no bound', 0, 62, 60, C.ink);
      g.restore();
    }
    const n2 = P(3.05, 3.6, 'outBack');
    if (n2 > .01) {
      g.save(); g.translate(540, 835); g.rotate(.012); g.scale(n2, n2);
      K.note(g, 0, 0, 790, 190, C.white, { lw: 7, id: 62 });
      K.txt(g, 'a search never knows', 0, -12, 56, C.ink);
      K.txt(g, 'it is done', 0, 58, 56, C.ink);
      K.line(g, -155, 76, 155, 79, 7, C.coral, P(3.65, 4.15, 'out3'), 63, { amp: 2 });
      g.restore();
    }
  };
})();
