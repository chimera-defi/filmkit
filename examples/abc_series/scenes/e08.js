// e08: rad(2 x 9 x 11): the primes are 2, 3, 3, 11; the repeated 3 is struck; 2 x 3 x 11 = 66 (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e08 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const T = [['2', 215, C.orange, 'from 2'], ['3', 435, C.green, 'from 9'], ['3', 655, C.green, 'from 9'], ['11', 875, C.sky, 'from 11']];
    const fade = 1 - .75 * P(2, 2.5, 'out3');
    T.forEach(([s, x, col, lab], i) => {
      const pp = P(.1 + i * .22, .55 + i * .22, 'outBack'); if (pp <= .01) return; const a = i === 2 ? fade : 1;
      g.save(); g.globalAlpha = a; g.translate(x, 250); g.scale(pp, pp); K.note(g, 0, 0, 170, 170, col, { id: 10 + i }); K.txt(g, s, 0, 40, 110, C.ink, { f: M }); g.restore();
      g.save(); g.globalAlpha = a * P(.5 + i * .22, .9 + i * .22, 'out3'); K.txt(g, lab, x, 410, 56, C.grey); g.restore();
    });
    K.cross(g, 655, 250, 90, 12, C.coral, P(1.3, 2, 'out3'), 71);
    const e = P(2.5, 3.1, 'out3');
    if (e > .01) { K.hl(g, 540, 600, 800, 150, C.mustard, e, .55); K.txt(g, '2 × 3 × 11', 540, 650, 150, C.ink, { f: M, a: e }); }
    const r = P(3.4, 4, 'outBack'); if (r > .01) K.txt(g, '= 66', 540, 930, 300, C.orange, { f: M, sc: r });
  };
})();
