// s04.js: Conductor N — primes where the curve pinches (mod 2, mod 3 for 1+8=9).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s04 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, 'WHERE DOES THE CURVE PINCH?', 540, 120, 840, 88, C.green, 42);

    // Left panel: smooth curve over R
    K.note(g, 285, 430, 410, 420, C.panel, { bc: C.white, border: 10 });
    K.txt(g, 'Smooth (over ℝ)', 285, 275, 34, C.ink);
    K.ecurve(g, 295, 455, 62, 46, -2.0, 0, 1.0, C.sky, 7, { clip: [95, 300, 380, 310], xmax: 2.6 });
    K.txt(g, '3 distinct roots', 285, 605, 30, C.grey);

    // Arrow from smooth to pinched
    K.arrow(g, 505, 430, 575, 430, 8, C.orange, e3(cl((t - 0.5) / 0.5)));

    // Right panel: pinched singular nodal curve (roots collide mod p!)
    const pinch = e3(cl((t - 0.8) / 1.5));
    const e1 = -2.0 * (1 - pinch) + 0.0 * pinch; // oval collapses toward 0!
    K.note(g, 795, 430, 410, 420, C.panel, { bc: C.coral, border: 10 });
    K.txt(g, 'Mod p  (roots collide)', 795, 275, 32, C.coral);
    K.ecurve(g, 790, 455, 62, 46, Math.min(-0.04, e1), 0, 1.0 - 0.96 * pinch, C.coral, 7, { clip: [605, 300, 380, 310], xmax: 2.8 });
    if (pinch > 0.7) {
      K.blob(g, 790, 455, 14, C.orange);
      K.txt(g, 'PINCH!', 790, 530, 34, C.orange);
    }
    K.txt(g, 'p divides Δ', 795, 605, 32, C.grey);

    // Conductor summary card
    const cP = ob(cl((t - 2.0) / 0.4));
    if (cP > 0) {
      K.note(g, 540, 825, 900, 235, C.steel, { bc: C.green, border: 12, sc: 0.92 + 0.08 * cP });
      K.txt(g, '72 = 2³ × 3²   →   bad primes:  2,  3', 540, 772, 42, C.ink, { a: cP });
      K.txt(g, 'Conductor  N  ≈  rad(abc)  =  2 × 3  =  6', 540, 868, 46, C.green, { a: cP });
    }
  };
})();
