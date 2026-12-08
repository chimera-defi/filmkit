// e16: the power 1 + 1/(n+1): n=1 gives 1.5, n=9 gives 1.1, n=99 gives 1.01; closer to 1 and K grows (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e16 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const R = [['n = 1', '1 + 1/2', '1.5', .2, C.sky], ['n = 9', '1 + 1/10', '1.1', 1.2, C.mustard], ['n = 99', '1 + 1/100', '1.01', 2.2, C.green]];
    R.forEach(([n, f, v, a, fill], i) => { const p = P(a, a + .5, 'outBack'); if (p <= .01) return; const y = 220 + i * 230;
      g.save(); g.translate(540, y); g.scale(p, p); K.note(g, 0, 0, 960, 170, fill, { id: 140 + i }); K.txt(g, n, -460, 22, 58, C.ink, { f: M, al: 'left' }); K.txt(g, f, -200, 22, 58, C.ink, { f: M, al: 'left' }); K.txt(g, '= ' + v, 150, 28, 80, C.ink, { f: M, al: 'left' }); g.restore(); });
    const ar = P(3, 3.7, 'out3'); K.arrow(g, 32, 190, 32, 190 + 500 * ar, 9, C.orange, ar, 150);
    const tg = P(3.7, 4.3, 'outBack'); if (tg > .01) { K.tag(g, 'closer to 1, and K grows', 540, 925, 860, 100, C.cobalt, 62, { sc: tg, rot: -.012 }); }
  };
})();
