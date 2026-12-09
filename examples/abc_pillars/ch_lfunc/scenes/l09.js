// l09.js: Why encryption stays unbroken — Number Fields vs Finite Fields (clock arithmetic) with NO BRIDGE.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l09 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 42);

    K.tag(g, 'DOES THIS BREAK ENCRYPTION?', 540, 118, 840, 84, C.coral, 42, { border: 10 });

    // Left domain: Number Fields (where ERH / abc / Vojta live)
    const pL = ob(cl(t / 0.4));
    K.note(g, 225, 515, 345, 550, C.violet, { sc: pL, border: 11, rot: -0.015 });
    K.txt(g, 'NUMBER', 225, 345, 52, C.white, { sc: pL });
    K.txt(g, 'FIELDS', 225, 408, 52, C.white, { sc: pL });
    K.txt(g, 'ℚ, ℚ(√2), F', 225, 502, 38, C.mustard, { sc: pL });
    K.txt(g, 'Rational points', 225, 595, 32, C.paper, { sc: pL });
    K.txt(g, 'ERH · Vojta · abc', 225, 650, 32, C.paper, { sc: pL });

    // Right domain: Finite Fields (where RSA & ECC live)
    const pR = ob(cl((t - 0.5) / 0.4));
    if (pR > 0.01) {
      K.note(g, 855, 515, 345, 550, C.green, { sc: pR, border: 11, rot: 0.015 });
      K.txt(g, 'FINITE', 855, 345, 52, C.dark, { sc: pR });
      K.txt(g, 'FIELDS', 855, 408, 52, C.dark, { sc: pR });
      K.txt(g, 'ℤ/pℤ · 𝔽_q', 855, 502, 38, C.forest, { sc: pR });
      K.txt(g, 'Clock arithmetic', 855, 595, 32, C.dark, { sc: pR });
      K.txt(g, 'RSA · ECC keys', 855, 650, 32, C.dark, { sc: pR });
    }

    // Center barrier wall slamming down
    const wallP = e3(cl((t - 1.2) / 0.45));
    if (wallP > 0.01) {
      K.line(g, 540, 215, 540, 215 + 610 * wallP, 16, C.coral, 1, 1, { dash: [26, 16] });
    }
    const pNo = ob(cl((t - 1.65) / 0.35));
    if (pNo > 0.01) {
      K.tag(g, 'NO BRIDGE', 540, 515, 224, 92, C.coral, 34, { sc: pNo, rot: -0.05, border: 9 });
    }

    const pBot = ob(cl((t - 2.3) / 0.38));
    if (pBot > 0.01) {
      K.tag(g, 'RSA & ELLIPTIC-CURVE CRYPTO: UNTOUCHED', 540, 905, 920, 96, C.mustard, 38, { sc: pBot, border: 9 });
    }
  };
})();
