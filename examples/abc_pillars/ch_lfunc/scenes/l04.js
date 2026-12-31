// l04.js: Rung 3 — Dedekind ζ_F(s) for EVERY number field F (December ExtendedRiemannHypothesis.lean).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l04 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 46);

    K.tag(g, 'RUNG 3  ·  EXTENDED RH (ERH)', 540, 116, 820, 84, C.violet, 44, { border: 10 });

    // Fan of number field extension cards lighting up
    const fields = [
      { x: 240, y: 315, lbl: 'ℚ(√2)',  col: C.cobalt,  t0: 0.2 },
      { x: 540, y: 285, lbl: 'ℚ(i)',   col: C.green,   t0: 0.45 },
      { x: 840, y: 315, lbl: 'ℚ(³√2)',  col: C.orange,  t0: 0.7 },
      { x: 240, y: 505, lbl: 'ℚ(ζ_p)', col: C.mustard, t0: 0.95 },
      { x: 540, y: 505, lbl: 'F / ℚ',  col: C.violet,  t0: 1.2 },
      { x: 840, y: 505, lbl: 'EVERY F', col: C.coral,  t0: 1.45 },
    ];

    fields.forEach((f, i) => {
      const p = ob(cl((t - f.t0) / 0.36));
      if (p <= 0.01) return;
      const bob = Math.sin(t * 2.5 + i * 0.9) * 5;
      K.tag(g, f.lbl, f.x, f.y + bob, 250, 118, f.col, 48, { sc: p, border: 9, rot: (i % 2 === 0 ? -0.025 : 0.025) });
    });

    // Converging arrows into Dedekind ζ_F(s) banner
    const pArr = e3(cl((t - 1.7) / 0.45));
    K.arrow(g, 280, 580, 440, 680, 8, C.mustard, pArr, 1);
    K.arrow(g, 540, 580, 540, 680, 8, C.mustard, pArr, 2);
    K.arrow(g, 800, 580, 640, 680, 8, C.mustard, pArr, 3);

    // Big ERH card + Lean filename
    const pERH = ob(cl((t - 2.0) / 0.38));
    if (pERH > 0.01) {
      K.note(g, 540, 770, 880, 145, C.paper, { sc: pERH, border: 11 });
      K.txt(g, 'ζ_F(s)  zeros all on  Re(s) = ½', 540, 766, 48, C.dark, { sc: pERH });
      K.txt(g, 'if match holds: every finite number field F', 540, 818, 34, C.violet, { sc: pERH });
    }

    const pFile = ob(cl((t - 2.6) / 0.35));
    if (pFile > 0.01) {
      K.tag(g, 'ExtendedRiemannHypothesis.lean', 540, 938, 860, 84, C.violet, 38, { sc: pFile, border: 8, f: 'monospace' });
    }
  };
})();
