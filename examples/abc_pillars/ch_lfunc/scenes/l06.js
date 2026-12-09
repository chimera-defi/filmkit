// l06.js: Dedekind Conjecture — ζ_F(s) / ζ(s) stays entire (no poles!), DedekindConjecture.lean.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l06 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 40);

    K.tag(g, 'DEDEKIND CONJECTURE', 540, 118, 720, 84, C.green, 44, { border: 10 });

    // Big fraction display: ζ_F(s) over ζ_ℚ(s)
    const pNum = ob(cl(t / 0.42));
    const pDen = ob(cl((t - 0.45) / 0.42));
    K.tag(g, 'ζ_F(s)', 540, 315, 420, 145, C.violet, 88, { sc: pNum, border: 11, rot: -0.012 });
    K.line(g, 240, 442, 840, 442, 12, C.white, e3(cl((t - 0.3) / 0.45)), 1);
    K.tag(g, 'ζ_ℚ(s)', 540, 568, 420, 145, C.cobalt, 88, { sc: pDen, border: 11, rot: 0.012 });

    // Result badge: ENTIRE (POLE-FREE)
    const pRes = ob(cl((t - 1.55) / 0.4));
    if (pRes > 0.01) {
      K.tag(g, '= ENTIRE  ·  ZERO ROGUE POLES', 540, 760, 860, 108, C.mustard, 42, { sc: pRes, border: 10 });
    }

    const pFile = ob(cl((t - 2.3) / 0.35));
    if (pFile > 0.01) {
      K.tag(g, 'DedekindConjecture.lean', 540, 918, 690, 86, C.steel, 40, { sc: pFile, bc: C.green, border: 9, tc: C.green, f: 'monospace' });
    }
  };
})();
