// r04.js: The catch — Roth's proof is ineffective (proves "finitely many", never where they stop).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r04 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, "ROTH'S CATCH: INEFFECTIVE PROOF", 540, 125, 860, 88, C.mustard, 40);

    // Long denominator timeline
    K.note(g, 540, 440, 920, 380, C.panel, { bc: C.white, border: 10 });
    const ly = 470;
    K.arrow(g, 125, ly, 955, ly, 7, C.ink, 1);

    const marks = [
      { x: 180, lbl: 'q = 10' },
      { x: 330, lbl: 'q = 10³' },
      { x: 485, lbl: 'q = 10⁹' },
      { x: 645, lbl: 'q = 10⁹⁹' },
    ];
    marks.forEach((m, idx) => {
      const p = ob(cl((t - 0.25 - idx * 0.25) / 0.3));
      if (p <= 0) return;
      K.line(g, m.x, ly - 18, m.x, ly + 18, 5, C.sky, 1);
      K.txt(g, m.lbl, m.x, ly + 58, 30, C.grey, { a: p });
    });

    // Drifting giant "?" gate to the right of q = 10^99
    const qP = ob(cl((t - 1.1) / 0.4));
    if (qP > 0) {
      const drift = 825 + Math.sin(t * 2.6) * 35;
      K.line(g, drift, 295, drift, 565, 9, C.mustard, 1, 0, { dash: [14, 10] });
      K.tag(g, '?', drift, 360, 108, 108, C.mustard, 70, { sc: qP });
      K.txt(g, 'WHERE?', drift, 602, 28, C.mustard);
    }

    // Bottom explanation card
    const bP = ob(cl((t - 1.9) / 0.4));
    if (bP > 0) {
      K.note(g, 540, 815, 900, 235, C.steel, { bc: C.mustard, border: 12, sc: 0.94 + 0.06 * bP });
      K.txt(g, 'Proof by contradiction:', 540, 765, 42, C.mustard, { a: bP });
      K.txt(g, '"There cannot be infinitely many…"', 540, 825, 38, C.ink, { a: bP });
      K.txt(g, 'but gives ZERO formula for where they stop.', 540, 888, 36, C.coral, { a: bP });
    }
  };
})();
