// s08.js: Second route to Fermat — plug A^n + B^n = C^n into Frey's curve.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s08 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    // Top Fermat equation
    K.tag(g, 'Aⁿ  +  Bⁿ  =  Cⁿ', 540, 130, 640, 112, C.coral, 64);

    // Frey curve card
    const p1 = ob(cl((t - 0.5) / 0.4));
    if (p1 > 0) {
      K.note(g, 540, 320, 900, 165, C.panel, { bc: C.white, border: 10, sc: 0.94 + 0.06 * p1 });
      K.txt(g, 'Frey curve:  y² = x(x − Aⁿ)(x + Bⁿ)', 540, 305, 42, C.ink);
      K.txt(g, '|Δ| = 16(ABC)²ⁿ       while       N ≤ ABC', 540, 370, 38, C.mustard);
    }

    // Arrow down
    K.arrow(g, 540, 420, 540, 495, 8, C.orange, e3(cl((t - 1.2) / 0.45)));

    // Szpiro clash box
    const p2 = ob(cl((t - 1.6) / 0.4));
    if (p2 > 0) {
      K.note(g, 540, 615, 900, 195, C.steel, { bc: C.orange, border: 12, sc: 0.94 + 0.06 * p2 });
      K.txt(g, 'Szpiro demands:', 540, 570, 34, C.grey);
      K.txt(g, '(ABC)²ⁿ  ≤  C · (ABC)⁶⁺ᵉ', 540, 650, 56, C.orange);
    }

    // Punchline: 2n <= 6 + eps!
    const p3 = ob(cl((t - 2.6) / 0.45));
    if (p3 > 0) {
      K.note(g, 540, 865, 880, 195, C.green, { border: 14, sc: 0.90 + 0.10 * p3 });
      K.txt(g, '2n  ≤  6 + ε   ⇒   n IS CRUSHED!', 540, 855, 50, C.dark);
      K.txt(g, 'A second, direct route to Fermat (for large n)', 540, 922, 32, C.dark);
    }
  };
})();
