// v09.js: EffectiveShafarevich & LangSilverman — two more pillars pulled along by Vojta.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v09 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;
    K.dust(g, t, 40);

    // Top card: EffectiveShafarevich
    const p1 = ob(cl(t / 0.42));
    K.note(g, 540, 290, 900, 320, C.green, { sc: p1, border: 13, rot: -0.012 });
    K.tag(g, 'EffectiveShafarevich*', 540, 195, 620, 74, C.steel, 38, { sc: p1, border: 6, tc: C.mustard, f: 'monospace' });
    K.txt(g, 'Finitely many curves with', 540, 298, 48, C.dark, { sc: p1 });
    K.txt(g, 'good reduction outside S', 540, 358, 48, C.dark, { sc: p1 });
    K.txt(g, '— with an explicit bound', 540, 418, 38, C.forest, { sc: p1 });

    // Connecting arrow
    K.arrow(g, 540, 470, 540, 560, 10, C.mustard, cl((t - 0.9) / 0.4), 3);

    // Bottom card: LangSilverman
    const p2 = ob(cl((t - 1.2) / 0.42));
    if (p2 > 0.01) {
      K.note(g, 540, 755, 900, 320, C.cobalt, { sc: p2, border: 13, rot: 0.012 });
      K.tag(g, 'LangSilverman*', 540, 660, 480, 74, C.mustard, 38, { sc: p2, border: 6, tc: C.dark, f: 'monospace' });
      K.txt(g, 'Canonical height lower bounds', 540, 762, 46, C.white, { sc: p2 });
      K.txt(g, 'for rational points on elliptic curves', 540, 822, 42, C.sky, { sc: p2 });
      K.txt(g, 'ĥ(P)  ≥  c · log |Δ_E|', 540, 886, 44, C.mustard, { sc: p2 });
    }
  };
})();
