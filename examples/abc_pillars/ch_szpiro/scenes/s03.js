// s03.js: Discriminant Delta = 16(abc)^2 — how stretched & huge the curve is.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s03 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    // Formula header
    K.tag(g, 'Δ  =  16 · (a · b · c)²', 540, 145, 780, 116, C.mustard, 58);

    // Animated curve stretching panel
    K.note(g, 540, 480, 900, 430, C.panel, { bc: C.white, border: 10 });
    const cx = 560, cy = 480;
    K.line(g, 120, cy, 960, cy, 3, 'rgba(244,241,234,.22)', 1);

    // Animate roots spreading apart to show curve ballooning
    const sp = 0.65 + 0.55 * e3(cl((t - 0.5) / 2.2));
    const e1 = -2.2 * sp, e2 = 0, e3r = 1.0 * sp;
    const clip = [105, 280, 870, 400];
    K.ecurve(g, cx, cy, 115, 42, e1, e2, e3r, C.mustard, 16, { clip, xmax: 3.8, a: 0.22 });
    K.ecurve(g, cx, cy, 115, 42, e1, e2, e3r, C.mustard, 7, { clip, xmax: 3.8 });

    // Root gap brackets
    const x1 = cx + e1 * 115, x2 = cx, x3 = cx + e3r * 115;
    K.blob(g, x1, cy, 12, C.orange);
    K.blob(g, x2, cy, 12, C.white);
    K.blob(g, x3, cy, 12, C.green);
    K.txt(g, 'gap b', (x1 + x2) / 2, cy - 150, 32, C.orange);
    K.txt(g, 'gap a', (x2 + x3) / 2, cy - 150, 32, C.green);
    K.line(g, x1, cy + 130, x3, cy + 130, 5, C.sky, 1);
    K.txt(g, 'total span  a + b = c', (x1 + x3) / 2, cy + 172, 32, C.sky);

    // Concrete number card for 1 + 8 = 9
    const cP = ob(cl((t - 1.7) / 0.4));
    if (cP > 0) {
      K.note(g, 540, 845, 860, 210, C.steel, { bc: C.mustard, border: 12, sc: 0.92 + 0.08 * cP });
      K.txt(g, 'For  1 + 8 = 9  (abc = 72):', 540, 800, 38, C.grey, { a: cP });
      K.txt(g, 'Δ = 16 × 72² = 82,944', 540, 888, 60, C.mustard, { a: cP });
    }
  };
})();
