// e13: 1 + 80 = 81: 80 = 2x2x2x2x5, 81 = 3x3x3x3; repeats struck; rad = 2 x 5 x 3 = 30; c = 81 is more (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e13 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    K.txt(g, '1 + 80 = 81', 540, 130, 96, C.cobalt, { f: M, a: P(0, .3, 'out3') });
    K.txt(g, '80 =', 150, 270, 90, C.ink, { f: M, al: 'center', a: P(0, .4, 'out3') }); K.txt(g, '81 =', 150, 470, 90, C.ink, { f: M, a: P(.5, .9, 'out3') });
    const r1 = [['2', C.orange], ['2', C.orange], ['2', C.orange], ['2', C.orange], ['5', C.mustard]], r2 = [['3', C.green], ['3', C.green], ['3', C.green], ['3', C.green]];
    const tile = (s, f, x, y, p, a, id, cp, cid) => {
      if (p <= .01) return;
      g.save(); g.translate(x, y); g.scale(p, p);
      const alpha = g.globalAlpha;
      g.globalAlpha = alpha * a;
      K.note(g, 0, 0, 110, 110, f, { id, lw: 6 });
      if (cp > 0) {
        g.save(); g.globalAlpha = alpha; g.scale(1 / p, 1 / p);
        K.cross(g, 0, 0, 52, 9, C.coral, cp, cid);
        g.restore();
      }
      K.txt(g, s, 0, 36, 78, C.ink, { f: M });
      g.restore();
    };
    const fd = 1 - .7 * P(2.4, 2.9, 'out3');
    r1.forEach(([s, f], i) => tile(s, f, 340 + i * 140, 235, P(.05 + i * .08, .45 + i * .08, 'outBack'), i == 1 || i == 2 || i == 3 ? fd : 1, 80 + i, i > 0 && i < 4 ? P(1.6 + i * .25, 2 + i * .25, 'out3') : 0, 100 + i));
    r2.forEach(([s, f], i) => tile(s, f, 340 + i * 140, 435, P(.6 + i * .08, 1 + i * .08, 'outBack'), i > 0 ? fd : 1, 90 + i, i ? P(1.9 + i * .25, 2.3 + i * .25, 'out3') : 0, 110 + i));
    K.txt(g, 'repeats do not count', 540, 590, 60, C.coral, { a: P(2.3, 2.8, 'out3') });
    const e = P(3, 3.6, 'out3'); if (e > .01) { K.hl(g, 540, 750, 920, 120, C.mustard, e, .55); K.txt(g, 'rad = 2 × 5 × 3 = 30', 540, 790, 74, C.ink, { f: M, a: e }); }
    const tg = P(3.8, 4.4, 'outBack'); if (tg > .01) K.tag(g, 'c = 81 is more than 30', 540, 895, 980, 110, C.coral, 62, { sc: tg, rot: -.015 });
  };
})();
