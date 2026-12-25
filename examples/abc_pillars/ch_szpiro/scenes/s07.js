// s07.js: Szpiro is a close cousin of abc — not abc in disguise (only the modified form matches).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s07 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    // Step 1: Szpiro inequality
    K.note(g, 540, 175, 880, 165, C.panel, { bc: C.orange, border: 10 });
    K.txt(g, 'SZPIRO (GEOMETRY)', 540, 140, 30, C.orange);
    K.txt(g, '16(a·b·c)²  ≤  C · rad(abc)⁶⁺ᵉ', 540, 215, 48, C.ink);

    // Step 2: what the conductor shares with rad
    const p2 = ob(cl((t - 1.3) / 0.4));
    if (p2 > 0) {
      K.note(g, 540, 430, 880, 150, C.steel, { bc: C.sky, border: 10, sc: 0.94 + 0.06 * p2 });
      K.txt(g, 'Bad primes  N  tracks  rad(abc)', 540, 445, 42, C.green);
      K.txt(g, 'a close cousin — not a twin', 540, 505, 30, C.sky);
    }

    // Step 3: ABC conjecture!
    const p3 = ob(cl((t - 2.5) / 0.45));
    if (p3 > 0) {
      K.note(g, 540, 780, 900, 210, C.cobalt, { border: 14, sc: 0.90 + 0.10 * p3 });
      K.txt(g, 'ABC CONJECTURE (ARITHMETIC)', 540, 733, 32, C.mustard);
      K.txt(g, 'c  ≤  K(ε) · rad(abc)¹⁺ᵉ', 540, 823, 66, C.white);
    }
  };
})();
