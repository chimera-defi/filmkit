// p05.js: Normal sum (5 + 8 = 13 -> rad = 130) vs ABC collapse (1 + 4374 = 4375 -> rad = 210).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.p05 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;

    // Top panel: normal sum (always visible at t=0)
    K.note(g, 540, 225, 940, 310, C.steel, { bc: C.grey, border: 10 });
    K.tag(g, 'TYPICAL SUM', 235, 130, 300, 58, C.grey, 34);
    K.txt(g, '5 + 8 = 13', 540, 240, 84, C.ink);
    K.txt(g, 'rad(abc) = 2 × 5 × 13 = 130  (10× bigger than 13)', 540, 330, 32, C.sky);

    // Bottom hero panel: 1 + 4374 = 4375 (slams in at t = 1.1)
    const p = ob(cl((t - 1.1) / 0.36));
    if (p > 0.02) {
      K.note(g, 540, 680, 940, 490, C.orange, { sc: 0.9 + 0.1 * p });
      K.txt(g, '1 + 4374 = 4375', 540, 565, 92, C.dark);

      // Two factor pills side by side
      const fp = ob(cl((t - 1.85) / 0.35));
      if (fp > 0.02) {
        K.tag(g, '4374 = 2 × 3⁷', 310, 690, 415, 92, C.mustard, 48, { sc: fp });
        K.tag(g, '4375 = 5⁴ × 7', 770, 690, 415, 92, C.green, 48, { sc: fp });
      }

      // Distinct primes summary pill
      const rp = ob(cl((t - 2.65) / 0.35));
      if (rp > 0.02) {
        K.tag(g, '4 primes: 2 · 3 · 5 · 7  →  rad(abc) = 210', 540, 835, 880, 94, C.steel, 38, { bc: C.white, border: 8, sc: rp });
      }
    }
  };
})();
