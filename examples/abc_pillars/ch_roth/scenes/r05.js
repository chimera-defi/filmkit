// r05.js: Effective Roth (EffectiveRoth.lean) — explicit stop sign rothExplicitThreshold.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r05 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, 'EffectiveRoth.lean', 540, 120, 620, 84, C.steel, 42, { bc: C.orange, tc: C.orange, f: 'monospace' });

    // Number line locking into a steel stop barrier
    K.note(g, 540, 445, 920, 405, C.panel, { bc: C.orange, border: 12 });
    const ly = 485;
    K.arrow(g, 125, ly, 955, ly, 7, C.ink, 1);

    // Barrier slams down at x = 580
    const slam = ob(cl((t - 0.5) / 0.45));
    const bx = 580;
    if (slam > 0) {
      K.line(g, bx, 280, bx, 605, 12, C.orange, slam);
      K.tag(g, 'rothExplicitThreshold', bx, 330, 470, 74, C.orange, 32, { f: 'monospace', sc: slam });
      // Safe region to the right
      K.note(g, 775, 485, 300, 110, C.forest, { bc: C.green, border: 6, r: 16, sc: slam });
      K.txt(g, 'NONE PAST HERE', 775, 496, 30, C.white, { a: slam });
      // Searchable finite box on the left
      K.txt(g, 'finite check', 345, 455, 32, C.sky, { a: slam });
      K.txt(g, 'q ≤ Q₀(α, ε)', 345, 535, 34, C.grey, { a: slam });
    }

    // Bottom theorem box
    const bP = ob(cl((t - 1.6) / 0.4));
    if (bP > 0) {
      K.note(g, 540, 825, 900, 220, C.cobalt, { border: 12, sc: 0.92 + 0.08 * bP });
      K.txt(g, 'q  >  Q₀(α, ε)   ⇒   |α − p/q|  ≥  1 / q²⁺ᵉ', 540, 815, 42, C.white, { a: bP });
      K.txt(g, 'Claims an explicit stop sign via effective abc', 540, 882, 32, C.sky, { a: bP });
    }
  };
})();
