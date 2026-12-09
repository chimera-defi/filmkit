// v04.js: Faltings 1983 ("finite, no bound") vs EffectiveFaltings ("explicit height ceiling").
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v04 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 40);

    // Left card: 1983 Faltings
    const pL = ob(cl(t / 0.4));
    K.note(g, 285, 480, 440, 620, C.paper, { sc: pL, border: 12, rot: -0.018 });
    K.tag(g, '1983 FALTINGS', 285, 250, 360, 74, C.steel, 38, { sc: pL, border: 6, tc: C.white });
    K.txt(g, 'FINITE', 285, 420, 84, C.dark, { sc: pL });
    K.txt(g, 'No search ceiling', 285, 495, 38, C.oxblood, { sc: pL });
    // Endless dashed arrow going up to "?"
    K.line(g, 285, 710, 285, 560, 9, C.oxblood, e3(cl((t - 0.5) / 0.6)), 1, { dash: [12, 12] });
    K.tag(g, 'H(P) ≤  ?', 285, 680, 310, 96, C.oxblood, 52, { sc: ob(cl((t - 0.9) / 0.35)), tc: C.white, border: 8 });

    // Right card: EffectiveFaltings (claimed)
    const pR = ob(cl((t - 1.2) / 0.4));
    if (pR > 0.01) {
      K.note(g, 795, 480, 440, 620, C.cobalt, { sc: pR, border: 12, rot: 0.018 });
      K.tag(g, 'CLAIMED (DEC)', 795, 250, 360, 74, C.mustard, 38, { sc: pR, border: 6, tc: C.dark });
      K.txt(g, 'EFFECTIVE', 795, 420, 70, C.white, { sc: pR });
      K.txt(g, 'Explicit height cap', 795, 495, 38, C.sky, { sc: pR });

      // Dropping ceiling bar
      const drop = e3(cl((t - 2.1) / 0.55));
      const barY = 550 + 60 * drop;
      K.line(g, 620, barY, 970, barY, 12, C.mustard, 1);
      K.tag(g, 'H(P) ≤ B(C)', 795, 685, 340, 96, C.green, 48, { sc: ob(cl((t - 2.4) / 0.35)), border: 8 });
    }

    // Bottom Lean filename chip
    const pChip = ob(cl((t - 3.0) / 0.35));
    if (pChip > 0.01) {
      K.tag(g, 'EffectiveFaltings.lean', 540, 895, 640, 90, C.mustard, 46, { sc: pChip, f: 'monospace' });
    }
  };
})();
