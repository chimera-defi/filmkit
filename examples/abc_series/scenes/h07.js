// h07: two crossed-out notes (Goldbach, twin primes), label 'not covered' (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.h07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    [['Goldbach', 300, C.sky, -.015], ['twin primes', 520, C.mustard, .015]].forEach(([s, y, c, r], i) => { const p = P(.2 + i * .3, .7 + i * .3, 'outBack'); if (p <= .01) return;
      g.save(); g.translate(540, y); g.scale(p, p); g.rotate(r); K.note(g, 0, 0, 800, 170, c, { lw: 8, id: 660 + i }); K.txt(g, s, 0, 26, 88, C.ink); g.restore();
      });
    const k = P(3.2, 3.9, 'outBack'); if (k > .01) K.tag(g, 'not covered', 540, 820, 640, 120, C.orange, 78, { sc: k, rot: -.02 });
  };
})();
