// r02.js: Convergents 3/2, 7/5, 17/12, 41/29 all beat 1/q^2.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r02 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;

    K.tag(g, 'PELL CONVERGENTS TO  √2', 540, 120, 760, 84, C.cobalt, 42);

    const rows = [
      { f: '3 / 2',   val: '1.5000', err: '0.08580', lim: '1/2² = 0.2500', col: C.sky,     t0: 0.15 },
      { f: '7 / 5',   val: '1.4000', err: '0.01421', lim: '1/5² = 0.0400', col: C.green,   t0: 0.75 },
      { f: '17 / 12', val: '1.4167', err: '0.00245', lim: '1/12² = 0.0069', col: C.mustard, t0: 1.35 },
      { f: '41 / 29', val: '1.4138', err: '0.00042', lim: '1/29² = 0.0012', col: C.orange,  t0: 1.95 },
    ];

    rows.forEach((r, idx) => {
      const p = ob(cl((t - r.t0) / 0.35));
      if (p <= 0) return;
      const y = 265 + idx * 155;
      K.note(g, 540, y, 910, 122, C.panel, { bc: r.col, border: 10, sc: 0.94 + 0.06 * p });
      K.tag(g, r.f, 200, y, 185, 76, r.col, 40, { border: 6, r: 14 });
      K.txt(g, `err = ${r.err}`, 510, y - 6, 36, C.ink);
      K.txt(g, `<  ${r.lim}`, 510, y + 36, 30, C.grey);
      K.tag(g, 'BEATS 1/q²', 845, y, 220, 62, C.green, 28, { border: 5, r: 12 });
    });

    const bP = ob(cl((t - 2.75) / 0.35));
    if (bP > 0) {
      K.tag(g, 'Exponent 2: infinitely many winners', 540, 915, 860, 96, C.paper, 44, { sc: 0.92 + 0.08 * bP });
    }
  };
})();
