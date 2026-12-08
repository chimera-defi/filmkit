// p04.js: Why repeats crush rad — 30 (no repeats: rad=30) vs 100 (2^2 * 5^2: rad=10, 10x smaller).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.p04 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.txt(g, 'REPEATS SHRINK rad', 540, 100, 64, C.ink);

    // Left panel: 30 = 2 × 3 × 5 (no repeats -> rad = 30)
    K.note(g, 285, 455, 445, 570, C.steel, { bc: C.sky, border: 10 });
    K.txt(g, '30', 285, 260, 96, C.sky);
    K.txt(g, '2 × 3 × 5', 285, 335, 50, C.ink);
    K.tag(g, 'no repeats', 285, 415, 310, 66, C.sky, 38);
    // Bar comparison inside left panel (baseline y = 665, full height 140)
    const lp = e3(cl((t - 0.25) / 0.85));
    const baseL = 655;
    K.line(g, 130, baseL, 440, baseL, 6, C.grey);
    g.fillStyle = C.sky;
    g.fillRect(160, baseL - 140 * lp, 100, 140 * lp);
    g.fillStyle = C.green;
    g.fillRect(305, baseL - 140 * lp, 100, 140 * lp);
    K.txt(g, 'n = 30', 210, 705, 34, C.ink);
    K.txt(g, 'rad 30', 355, 705, 34, C.green);

    // Right panel: 100 = 2² × 5² (two repeats -> rad = 10)
    const rp = ob(cl((t - 0.8) / 0.35));
    if (rp > 0.02) {
      K.note(g, 795, 455, 445, 570, C.steel, { bc: C.orange, border: 10, sc: 0.92 + 0.08 * rp });
      K.txt(g, '100', 795, 260, 96, C.orange);
      K.txt(g, '2² × 5²', 795, 335, 54, C.ink);
      K.tag(g, 'two repeats', 795, 415, 325, 66, C.orange, 38);
      const bp = e3(cl((t - 1.1) / 0.85));
      K.line(g, 640, baseL, 950, baseL, 6, C.grey);
      g.fillStyle = C.orange;
      g.fillRect(670, baseL - 160 * bp, 100, 160 * bp);
      g.fillStyle = C.mustard;
      g.fillRect(815, baseL - 16 * bp, 100, 16 * bp);
      K.txt(g, 'n = 100', 720, 705, 34, C.ink);
      K.txt(g, 'rad 10', 865, 705, 34, C.mustard);
    }

    // Bottom takeaway badge
    const footP = ob(cl((t - 2.3) / 0.35));
    if (footP > 0.02) {
      K.tag(g, '100  →  rad = 10  (10× smaller)', 540, 880, 900, 118, C.mustard, 56, { sc: footP });
    }
  };
})();
