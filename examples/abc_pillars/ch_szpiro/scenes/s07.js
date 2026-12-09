// s07.js: Take the 6th root — Szpiro is literally abc in geometric clothes!
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s07 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    // Step 1: Szpiro inequality
    K.note(g, 540, 175, 880, 165, C.panel, { bc: C.orange, border: 10 });
    K.txt(g, 'SZPIRO (GEOMETRY)', 540, 140, 30, C.orange);
    K.txt(g, '16(a·b·c)²  ≤  C · rad(abc)⁶⁺ᵉ', 540, 215, 48, C.ink);

    // Arrow 1: 6th root
    const a1 = e3(cl((t - 0.8) / 0.5));
    K.arrow(g, 540, 275, 540, 380, 9, C.mustard, a1);
    if (a1 > 0.3) {
      K.tag(g, 'TAKE THE 6TH ROOT', 760, 328, 350, 66, C.mustard, 28);
    }

    // Step 2: Intermediate bridge (a, b < c => c^2 ~ (abc)^(2/3))
    const p2 = ob(cl((t - 1.3) / 0.4));
    if (p2 > 0) {
      K.note(g, 540, 490, 880, 175, C.steel, { bc: C.sky, border: 10, sc: 0.94 + 0.06 * p2 });
      K.txt(g, 'Size of curve  |Δ|¹ᐟ⁶  tracks  c', 540, 465, 42, C.sky);
      K.txt(g, 'Bad primes  N  tracks  rad(abc)', 540, 535, 42, C.green);
    }

    // Arrow 2
    const a2 = e3(cl((t - 2.1) / 0.5));
    K.arrow(g, 540, 595, 540, 695, 9, C.cobalt, a2);

    // Step 3: ABC conjecture!
    const p3 = ob(cl((t - 2.5) / 0.45));
    if (p3 > 0) {
      K.note(g, 540, 825, 900, 210, C.cobalt, { border: 14, sc: 0.90 + 0.10 * p3 });
      K.txt(g, 'ABC CONJECTURE (ARITHMETIC)', 540, 778, 32, C.mustard);
      K.txt(g, 'c  ≤  K(ε) · rad(abc)¹⁺ᵉ', 540, 868, 66, C.white);
    }
  };
})();
