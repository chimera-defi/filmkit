// p03.js: Drop the repeats — rad(60) = 2 × 3 × 5 = 30.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.p03 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.txt(g, 'rad(n) = DISTINCT PRIMES ONLY', 540, 98, 52, C.ink);

    // Top row: 60 = [2] [2] [3] [5]
    K.txt(g, '60 =', 135, 295, 76, C.ink);
    const xs = [305, 505, 705, 905];
    const crossP = e3(cl((t - 0.85) / 0.45));
    const dropY = 38 * e3(cl((t - 1.35) / 0.45));

    // Card 0: 2 (kept)
    K.tag(g, '2', xs[0], 270, 148, 154, C.cobalt, 96);
    // Card 1: 2 (duplicate -> crossed out & dimmed)
    K.tag(g, '2', xs[1], 270 + dropY, 148, 154, C.cobalt, 96, { a: 1 - 0.58 * crossP });
    if (crossP > 0.01) {
      K.cross(g, xs[1], 270 + dropY, 64, 14, C.coral, crossP, 21);
      K.tag(g, 'repeat', xs[1], 162, 165, 54, C.coral, 34, { a: crossP });
    }
    // Card 2: 3 (kept)
    K.tag(g, '3', xs[2], 270, 148, 154, C.green, 96);
    // Card 3: 5 (kept)
    K.tag(g, '5', xs[3], 270, 148, 154, C.mustard, 96);

    // Arrow down to distinct primes
    const arrP = e3(cl((t - 1.55) / 0.4));
    if (arrP > 0.01) {
      K.arrow(g, 540, 395, 540, 515, 10, C.green, arrP, 33);
    }

    // Middle row: rad(60) = 2 × 3 × 5
    const midP = ob(cl((t - 1.85) / 0.35));
    if (midP > 0.02) {
      K.txt(g, 'rad(60) =', 225, 645, 64, C.ink, { a: cl(midP) });
      K.tag(g, '2', 455, 622, 132, 136, C.cobalt, 84, { sc: midP });
      K.txt(g, '×', 562, 645, 58, C.ink, { a: cl(midP) });
      K.tag(g, '3', 668, 622, 132, 136, C.green, 84, { sc: midP });
      K.txt(g, '×', 775, 645, 58, C.ink, { a: cl(midP) });
      K.tag(g, '5', 880, 622, 132, 136, C.mustard, 84, { sc: midP });
    }

    // Bottom hero result: rad(60) = 30 (smaller than 60)
    const resP = ob(cl((t - 2.65) / 0.38));
    if (resP > 0.02) {
      K.tag(g, 'rad(60) = 30  (< 60)', 540, 860, 820, 128, C.green, 72, { sc: resP });
    }
  };
})();
