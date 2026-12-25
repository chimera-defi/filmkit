// s10.js: Lean repo status — SzpiroConjecture.lean & SzpiroConjectureSharp.lean (proofs posted 14 Dec, computer-checked).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s10 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;

    K.tag(g, 'IN THE LEAN REPO', 540, 125, 620, 84, C.steel, 42, { bc: C.white });

    // File card 1
    const p1 = ob(cl((t - 0.3) / 0.4));
    K.note(g, 540, 340, 880, 195, C.panel, { bc: C.cobalt, border: 12, sc: 0.94 + 0.06 * p1 });
    K.txt(g, 'SzpiroConjecture.lean', 145, 315, 44, C.sky, { al: 'left', f: 'monospace' });
    K.txt(g, 'Effective bound  |Δ| ≤ C(ε) · N⁶⁺ᵉ  stated', 145, 385, 34, C.ink, { al: 'left' });

    // File card 2
    const p2 = ob(cl((t - 0.9) / 0.4));
    if (p2 > 0) {
      K.note(g, 540, 585, 880, 195, C.panel, { bc: C.violet, border: 12, sc: 0.94 + 0.06 * p2 });
      K.txt(g, 'SzpiroConjectureSharp.lean', 145, 560, 44, C.violet, { al: 'left', f: 'monospace' });
      K.txt(g, 'Sharpened exponent & Frey-curve link stated', 145, 630, 34, C.ink, { al: 'left' });
    }

    // Status banner
    const p3 = ob(cl((t - 1.7) / 0.4));
    if (p3 > 0) {
      K.note(g, 540, 845, 880, 195, C.coral, { border: 14, sc: 0.90 + 0.10 * p3 });
      K.txt(g, 'As of 24 Dec: proofs posted 14 Dec, computer-checked', 540, 830, 30, C.dark, { sc: 0.90 + 0.10 * p3 });
      K.txt(g, 'Statement match still open; no peer review found', 540, 888, 30, C.dark, { sc: 0.90 + 0.10 * p3 });
    }
  };
})();
