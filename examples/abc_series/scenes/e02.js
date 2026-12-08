// e02: primes 2, 3, 5, 7, 11, 13 light up among the numbers 2..16 (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace', PR = new Set([2, 3, 5, 7, 11, 13]);
    for (let n = 2; n <= 16; n++) {
      const i = n - 2, x = 160 + (i % 5) * 190, y = 250 + Math.floor(i / 5) * 215, s = P(.05 + i * .08, .45 + i * .08, 'outBack'), lit = PR.has(n) ? P(2.2 + 0.18 * [2, 3, 5, 7, 11, 13].indexOf(n), 2.6 + 0.18 * [2, 3, 5, 7, 11, 13].indexOf(n), 'outBack') : 0;
      if (s <= .01) continue; g.save(); g.translate(x, y); g.scale(s * (1 + .08 * Math.sin(lit * Math.PI)), s * (1 + .08 * Math.sin(lit * Math.PI)));
      K.note(g, 0, 0, 150, 150, lit > .5 ? C.orange : C.white, { id: n, lw: 6, off: 7 });
      K.txt(g, String(n), 0, 36, 96, lit > .5 ? C.ink : C.grey, { f: M });
      g.restore();
    }
    const tp = P(3.3, 3.9, 'outBack'); if (tp > .01) K.tag(g, 'the building blocks', 540, 905, 720, 110, C.sky, 66, { sc: tp, rot: -.02 });
  };
})();
