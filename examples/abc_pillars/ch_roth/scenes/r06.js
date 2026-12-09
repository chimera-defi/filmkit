// r06.js: Ridout's Theorem (1957) — restrict denominator primes to a fixed set S -> wall drops from 2+eps to 1+eps!
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r06 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, "RIDOUT'S TWIST  ·  FIXED PRIMES", 540, 120, 820, 84, C.violet, 40);

    // Left card: General Roth (any denominator q)
    K.note(g, 285, 455, 415, 450, C.panel, { bc: C.sky, border: 10 });
    K.txt(g, 'ROTH (any q)', 285, 295, 36, C.sky);
    K.txt(g, 'q = any integer', 285, 360, 30, C.grey);
    K.tag(g, '1 / q²⁺ᵉ', 285, 480, 290, 120, C.cobalt, 54);
    K.txt(g, 'wall at', 285, 600, 30, C.grey);
    K.txt(g, 'exponent 2 + ε', 285, 645, 34, C.ink);

    // Arrow between cards
    K.arrow(g, 505, 455, 575, 455, 9, C.mustard, e3(cl((t - 0.6) / 0.5)));

    // Right card: Ridout (q built from fixed primes S = {2, 3, 5})
    const p2 = ob(cl((t - 1.0) / 0.4));
    if (p2 > 0) {
      K.note(g, 795, 455, 415, 450, C.panel, { bc: C.violet, border: 12, sc: 0.94 + 0.06 * p2 });
      K.txt(g, 'RIDOUT (S-units)', 795, 295, 34, C.violet);
      K.txt(g, 'q = 2ᵃ · 3ᵇ · 5ᶜ', 795, 360, 32, C.mustard);
      K.tag(g, '1 / q¹⁺ᵉ', 795, 480, 290, 120, C.orange, 54);
      K.txt(g, 'wall drops to', 795, 600, 30, C.grey);
      K.txt(g, 'exponent 1 + ε !', 795, 645, 34, C.orange);
    }

    // Bottom punchline
    const bP = ob(cl((t - 2.1) / 0.4));
    if (bP > 0) {
      K.tag(g, 'Fewer primes allowed  ⇒  much tighter wall', 540, 845, 890, 112, C.paper, 40, { sc: 0.92 + 0.08 * bP });
    }
  };
})();
