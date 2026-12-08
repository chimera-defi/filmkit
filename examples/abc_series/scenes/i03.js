(() => { window.SCENES = window.SCENES || {};
  window.SCENES.i03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    const np = P(0, .5, 'outBack');
    g.save(); g.translate(540, 500); g.scale(np, np); K.note(g, 0, 0, 760, 780, C.white, { lw: 7, id: 620 });
    for (let i = 0; i < 6; i++) { const y = -300 + i * 115;
      K.rect(g, -250, y, 90, 90, 8, C.ink, P(.2 + i * .1, .6 + i * .1, 'out3'), 621 + i, { amp: 1.5 });
      K.line(g, -170, y, 280 - (i % 3) * 70, y, 14, C.grey, P(.3 + i * .1, .9 + i * .1, 'out3'), 630 + i, { amp: 2 });
      K.check(g, -250, y, 42, 14, C.green, P(1 + i * .55, 1.4 + i * .55, 'out3'), 640 + i); }
    g.restore();
    const h = P(.3, .9, 'outBack'); if (h > .01) K.tag(g, 'every step', 540, 945, 560, 90, C.green, 60, { sc: h, rot: .01, id: 650 });
  };
})();
