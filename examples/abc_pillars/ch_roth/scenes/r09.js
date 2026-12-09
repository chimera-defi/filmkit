// r09.js: How Effective Subspace solves Skolem — exponential sum = 0 -> explicit cutoff N_0.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r09 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    // Step 1: Closed form of linear recurrence
    K.note(g, 540, 175, 900, 165, C.panel, { bc: C.mustard, border: 10 });
    K.txt(g, 'ANY LINEAR RECURRENCE', 540, 140, 30, C.mustard);
    K.txt(g, 'uₙ  =  c₁λ₁ⁿ + c₂λ₂ⁿ + … + cₖλₖⁿ  =  0', 540, 215, 42, C.ink);

    // Arrow 1
    K.arrow(g, 540, 275, 540, 365, 9, C.sky, e3(cl((t - 0.6) / 0.5)));

    // Step 2: Subspace theorem applies!
    const p2 = ob(cl((t - 1.0) / 0.4));
    if (p2 > 0) {
      K.note(g, 540, 480, 900, 185, C.cobalt, { border: 12, sc: 0.94 + 0.06 * p2 });
      K.txt(g, 'EFFECTIVE SUBSPACE THEOREM', 540, 442, 34, C.mustard);
      K.txt(g, 'Forces an explicit cutoff  N₀', 540, 515, 52, C.white);
    }

    // Arrow 2
    K.arrow(g, 540, 590, 540, 680, 9, C.green, e3(cl((t - 1.8) / 0.5)));

    // Step 3: Algorithm!
    const p3 = ob(cl((t - 2.2) / 0.45));
    if (p3 > 0) {
      K.note(g, 540, 820, 900, 225, C.green, { border: 14, sc: 0.90 + 0.10 * p3 });
      K.txt(g, 'CHECK  n = 0, 1, …, N₀  AND STOP', 540, 800, 46, C.dark);
      K.txt(g, 'Decidable for every order  (if the proof holds!)', 540, 875, 34, C.dark);
    }
  };
})();
