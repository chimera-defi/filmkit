// s06.js: Szpiro's Conjecture (1981) — |Delta| <= C(eps) * N^(6 + eps).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s06 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, "LUCIEN SZPIRO  ·  1981", 540, 120, 620, 80, C.steel, 38, { bc: C.orange, tc: C.orange });

    // Hero inequality card
    const hP = ob(cl((t - 0.15) / 0.45));
    K.note(g, 540, 345, 920, 235, C.orange, { border: 14, sc: 0.92 + 0.08 * hP });
    K.txt(g, '|Δ_min|  ≤  C(ε) · N⁶⁺ᵉ', 540, 355, 80, C.dark);
    K.txt(g, 'Minimal discriminant, every elliptic curve over ℚ  (ε > 0)', 540, 425, 30, C.dark);

    // Visual ceiling diagram: log |Delta| vs log N with slope 6 ceiling
    K.note(g, 540, 735, 900, 420, C.panel, { bc: C.white, border: 10 });
    const x0 = 165, y0 = 885, x1 = 925, y1 = 580;
    K.arrow(g, x0, y0, x1, y0, 5, C.grey, 1);
    K.arrow(g, x0, y0, x0, y1, 5, C.grey, 1);
    K.txt(g, 'log N  (conductor)', 770, 925, 28, C.grey);
    K.txt(g, 'log |Δ|', 248, 595, 28, C.grey);

    // Ceiling line slope 6+eps
    const lp = e3(cl((t - 0.8) / 0.9));
    K.line(g, x0, y0 - 20, x0 + (x1 - x0) * lp, y0 - 260 * lp, 9, C.orange, 1, 0, { dash: [18, 12] });
    if (lp > 0.7) {
      K.txt(g, 'CEILING:  6 + ε', 725, 625, 34, C.orange);
    }

    // Scattered elliptic curves underneath the ceiling
    const pts = [
      [0.14, 0.04], [0.24, 0.13], [0.33, 0.22], [0.42, 0.30], [0.51, 0.36],
      [0.60, 0.46], [0.70, 0.50], [0.78, 0.63], [0.87, 0.72], [0.48, 0.35],
    ];
    pts.forEach(([fx, fy], idx) => {
      const dp = ob(cl((t - 1.3 - idx * 0.12) / 0.25));
      if (dp <= 0) return;
      K.blob(g, x0 + fx * (x1 - x0 - 40), y0 - 25 - fy * 240, 11 * dp, idx === 7 ? C.mustard : C.sky);
    });
  };
})();
