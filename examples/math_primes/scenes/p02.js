// p02.js: Fundamental Theorem of Arithmetic — unique prime fingerprints for 60, 84, 100.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.p02 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;
    K.txt(g, 'PRIME FINGERPRINTS', 540, 100, 62, C.ink);

    const rows = [
      { y: 265, n: '60',  nc: C.orange, delay: 0.0, parts: [['2²', C.cobalt], ['3', C.green], ['5', C.mustard]] },
      { y: 495, n: '84',  nc: C.violet, delay: 1.0, parts: [['2²', C.cobalt], ['3', C.green], ['7', C.coral]] },
      { y: 725, n: '100', nc: C.sky,    delay: 2.0, parts: [['2²', C.cobalt], ['5²', C.mustard]] },
    ];

    rows.forEach((r) => {
      const p = r.delay === 0 ? 1 : ob(cl((t - r.delay) / 0.32));
      if (p <= 0.02) return;
      K.tag(g, r.n, 175, r.y, 210, 140, r.nc, 82, { sc: p });
      K.txt(g, '=', 325, r.y + 28, 76, C.ink, { a: cl(p) });

      r.parts.forEach(([lbl, col], j) => {
        const px = 460 + j * 235;
        K.tag(g, lbl, px, r.y, 155, 140, col, 76, { sc: p });
        if (j < r.parts.length - 1) {
          K.txt(g, '×', px + 118, r.y + 24, 62, C.ink, { a: cl(p) });
        }
      });
    });

    const footP = ob(cl((t - 3.0) / 0.35));
    if (footP > 0.02) {
      K.tag(g, 'Every whole number: one unique recipe', 540, 915, 920, 96, C.steel, 44, { bc: C.cobalt, border: 9, sc: footP });
    }
  };
})();
