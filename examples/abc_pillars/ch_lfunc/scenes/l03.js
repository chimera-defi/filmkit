// l03.js: Rung 2 — Dirichlet L(s, χ) (Nov certified GRH) with character wheel mod q.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l03 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.dust(g, t, 40);

    K.tag(g, 'RUNG 2  ·  DIRICHLET L(s, χ)', 540, 118, 820, 82, C.green, 42, { border: 10 });

    // Left: Character wheel χ(n) mod q rotating on unit circle
    const wx = 305, wy = 485, wr = 175;
    K.note(g, wx, wy, 420, 440, '#13241e', { bc: C.green, border: 9, r: 24 });
    K.ring(g, wx, wy, wr, 7, C.green, 0.85);
    K.txt(g, 'χ (mod q)', wx, wy + 18, 48, C.white);
    for (let k = 0; k < 6; k++) {
      const ang = (k / 6) * K.TAU + t * 0.7;
      const px = wx + Math.cos(ang) * wr;
      const py = wy + Math.sin(ang) * wr;
      K.blob(g, px, py, 16, k % 2 === 0 ? C.mustard : C.orange, { border: 4 });
    }

    // Arrow feeding into L(s, χ) critical line on the right
    K.arrow(g, 525, 485, 615, 485, 10, C.mustard, e3(cl((t - 0.5) / 0.5)), 2);

    // Right: L(s, χ) critical line
    const lx = 790;
    K.note(g, lx, wy, 330, 440, '#131826', { bc: C.mustard, border: 9, r: 24 });
    K.line(g, lx, 300, lx, 670, 10, C.mustard, 1, 3, { dash: [18, 14] });
    [340, 420, 500, 580, 645].forEach((zy, i) => {
      const p = e3(cl((t - 0.8 - i * 0.16) / 0.45));
      const zx = FK.lerp(lx + (i % 2 === 0 ? -90 : 90), lx, p);
      K.blob(g, zx, zy, 15, p > 0.98 ? C.green : C.sky, { border: 4 });
    });

    // Bottom formula + Nov GRH badge
    const pBot = ob(cl((t - 2.1) / 0.4));
    if (pBot > 0.01) {
      K.tag(g, 'L(s, χ) = Σ χ(n) / nˢ   ·   NOV GRH', 540, 860, 890, 108, C.mustard, 42, { sc: pBot, border: 10 });
    }
  };
})();
