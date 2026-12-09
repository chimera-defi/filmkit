// r03.js: Roth's Theorem (1958 Fields Medal) — nudge exponent to 2 + eps and fractions bounce off.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r03 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, 'KLAUS ROTH  ·  1958 FIELDS MEDAL', 540, 118, 820, 80, C.green, 38);

    // Chart card: error vs q showing 1/q^2 (green) vs 1/q^(2+eps) (coral wall)
    K.note(g, 540, 490, 920, 560, C.panel, { bc: C.white, border: 10 });
    const x0 = 155, y0 = 710, x1 = 935, y1 = 265;
    K.arrow(g, x0, y0, x1, y0, 5, C.grey, 1);
    K.arrow(g, x0, y0, x0, y1, 5, C.grey, 1);
    K.txt(g, 'denominator  q  →', 785, 748, 28, C.grey);
    K.txt(g, 'error', 230, 285, 28, C.grey);

    // Curve 1: 1/q^2 (upper dashed green)
    const p1 = e3(cl((t - 0.25) / 0.8));
    const c1 = [], c2 = [];
    for (let i = 0; i <= 50; i++) {
      const u = i / 50;
      const px = x0 + 30 + u * 720;
      const y_sq = y0 - 40 - 340 * Math.pow(1 - u * 0.86, 2.0);
      const y_ro = y0 - 40 - 340 * Math.pow(1 - u * 0.86, 3.1);
      c1.push([px, y_sq]);
      c2.push([px, y_ro]);
    }
    K.stroke(g, c1, 7, C.green, p1, 0, { dash: [14, 10] });
    K.txt(g, '1 / q²  (infinitely many)', 695, 435, 30, C.green, { a: p1 });

    // Curve 2: 1/q^(2+eps) (solid coral wall)
    const p2 = e3(cl((t - 0.9) / 0.9));
    K.stroke(g, c2, 10, C.coral, p2);
    K.txt(g, '1 / q²⁺ᵉ  WALL', 585, 682, 32, C.coral, { a: p2 });

    // Convergent dots: early ones sneak under, large q (like 577/408) stay ABOVE the 2+eps wall!
    const dots = [
      { u: 0.10, dy: 25,  below: true,  lbl: '3/2' },
      { u: 0.24, dy: 16,  below: true,  lbl: '7/5' },
      { u: 0.42, dy: -28, below: false, lbl: '41/29' },
      { u: 0.68, dy: -60, below: false, lbl: '577/408' },
      { u: 0.88, dy: -62, below: false, lbl: '…' },
    ];
    dots.forEach((d, idx) => {
      const dp = ob(cl((t - 1.5 - idx * 0.22) / 0.3));
      if (dp <= 0) return;
      const px = x0 + 30 + d.u * 720;
      const pyWall = y0 - 40 - 340 * Math.pow(1 - d.u * 0.86, 3.1);
      const py = pyWall + d.dy;
      K.blob(g, px, py, 11 * dp, d.below ? C.mustard : C.sky);
      K.txt(g, d.lbl, px, py - 24, 26, C.ink, { a: dp });
    });

    const bP = ob(cl((t - 2.6) / 0.35));
    if (bP > 0) {
      K.tag(g, 'ONLY FINITELY MANY BEAT  1/q²⁺ᵉ', 540, 895, 860, 106, C.coral, 42, { sc: 0.92 + 0.08 * bP });
    }
  };
})();
