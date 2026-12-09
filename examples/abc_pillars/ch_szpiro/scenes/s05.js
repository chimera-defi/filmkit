// s05.js: Scale shock — 1 + 4374 = 4375 has tiny rad = 210 but colossal Delta = 5.86 x 10^15.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s05 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    // Header equation
    K.tag(g, '1  +  4374  =  4375', 540, 130, 720, 108, C.violet, 62);
    K.txt(g, '4374 = 2 · 3⁷          4375 = 5⁴ · 7', 540, 232, 36, C.grey);

    // Log-scale visual bar comparison card
    K.note(g, 540, 560, 920, 540, C.panel, { bc: C.white, border: 10 });

    // Bar 1: Conductor / radical (210)
    const p1 = e3(cl((t - 0.4) / 0.7));
    K.txt(g, 'Distinct primes (N ≈ rad)', 125, 360, 34, C.green, { al: 'left' });
    K.note(g, 125 + 95 * p1, 415, Math.max(24, 190 * p1), 64, C.green, { border: 6, r: 12 });
    K.txt(g, '2 × 3 × 5 × 7  =  210', 345, 428, 38, C.ink, { al: 'left', a: p1 });

    // Bar 2: N^6 (8.58 x 10^13)
    const p2 = e3(cl((t - 1.2) / 0.8));
    K.txt(g, 'Conductor raised to 6th power  (210⁶)', 125, 535, 34, C.sky, { al: 'left' });
    K.note(g, 125 + 315 * p2, 590, Math.max(24, 630 * p2), 64, C.cobalt, { border: 6, r: 12 });
    K.txt(g, '8.58 × 10¹³', 775, 603, 34, C.sky, { al: 'left', a: p2 });

    // Bar 3: Discriminant Delta (5.86 x 10^15)
    const p3 = e3(cl((t - 2.0) / 0.9));
    K.txt(g, 'Discriminant  |Δ| = 16(abc)²', 125, 710, 34, C.orange, { al: 'left' });
    K.note(g, 125 + 385 * p3, 765, Math.max(24, 770 * p3), 68, C.orange, { border: 6, r: 12 });
    K.txt(g, '5.86 × 10¹⁵', 510, 779, 44, C.dark, { a: p3 });

    // Bottom callout
    const bP = ob(cl((t - 2.9) / 0.35));
    if (bP > 0) {
      K.tag(g, 'Only 4 primes  →  16-digit Δ !', 540, 925, 780, 98, C.mustard, 46, { sc: 0.92 + 0.08 * bP });
    }
  };
})();
