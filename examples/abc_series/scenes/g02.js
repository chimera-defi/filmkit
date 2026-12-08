// g02: a new note i, then i x i = -1 (5 s)
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.g02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const p = P(0, .6, 'outBack'), bob = Math.sin(t * 2) * 5;
    g.save(); g.translate(540, 360 + bob); g.scale(p, p); g.rotate(-.05);
    K.blob(g, 0, 0, 190, C.mustard, { lw: 9, id: 420 }); K.txt(g, 'i', 0, 70, 220, C.ink); g.restore();
    K.txt(g, 'a new number', 540, 640, 64, C.ink, { a: P(.7, 1.2, 'out3') });
    const q = P(1.8, 2.6, 'out3');
    if (q > .01) { K.txt(g, 'i × i = −1', 540, 860, 130, C.ink, { a: q, sc: .9 + .1 * q });
      K.line(g, 190, 900, 890, 904, 9, C.coral, P(2.8, 3.6, 'out3'), 421, { amp: 2 }); }
  };
})();
