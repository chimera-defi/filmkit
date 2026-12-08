// g04: 5 breaks into (2+i) x (2-i) (5 s)
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.g04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const p = P(0, .5, 'outBack'), split = P(1.6, 2.4, 'outBack'), bob = Math.sin(t * 2) * 4;
    if (split < .5) K.blob(g, 540, 330 + bob, 140 * p, C.mustard, { lw: 9, id: 480 });
    if (split < .5) K.txt(g, '5', 540, 400 + bob, 190, C.ink, { a: p });
    else { K.txt(g, '5', 540, 280, 110, C.grey, { a: .8 }); }
    K.arrow(g, 440, 460, 350, 540, 8, C.ink, P(1.2, 2, 'out3'), 481, { amp: 2 });
    K.arrow(g, 640, 460, 730, 540, 8, C.ink, P(1.3, 2.1, 'out3'), 490, { amp: 2 });
    const r = split;
    if (r > .01) { g.save(); g.translate(0, bob * .5);
      K.blob(g, 270, 700, 160 * r, C.sky, { lw: 9, id: 500 }); K.blob(g, 810, 700, 160 * r, C.coral, { lw: 9, id: 501 });
      K.txt(g, '2 + i', 270, 730, 80, C.ink, { a: r }); K.txt(g, '2 − i', 810, 730, 80, C.ink, { a: r });
      K.cross(g, 540, 700, 44, 12, C.ink, P(2.4, 3, 'out3'), 502); g.restore(); }
    K.txt(g, '5 is no longer prime', 540, 940, 56, C.ink, { a: P(3.4, 4, 'out3') });
  };
})();
