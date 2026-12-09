// v03.js: Curves with 2+ holes (genus >= 2) — Mordell / Faltings: finitely many rational points.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v03 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 40);

    K.tag(g, 'GENUS g ≥ 2  ·  MORDELL / FALTINGS', 540, 124, 860, 82, C.steel, 40, { bc: C.cobalt, border: 9, tc: C.sky });

    // Stylized 2-hole surface (double-torus) card in center
    const sc = 0.88 + 0.12 * e3(cl(t / 0.55));
    const bob = Math.sin(t * 2.1) * 5;
    g.save();
    g.translate(540, 465 + bob);
    g.scale(sc, sc);

    // Shadow
    g.fillStyle = 'rgba(0,0,0,0.48)';
    g.beginPath();
    g.roundRect(-390 + 12, -175 + 16, 780, 350, 175);
    g.fill();

    // Cream die-cut border
    g.fillStyle = C.white;
    g.beginPath();
    g.roundRect(-398, -183, 796, 366, 183);
    g.fill();

    // Cobalt double-torus body
    g.fillStyle = C.cobalt;
    g.beginPath();
    g.roundRect(-384, -169, 768, 338, 169);
    g.fill();

    // Two crisp holes (cutouts showing brushed steel)
    [-165, 165].forEach(hx => {
      g.fillStyle = C.white;
      g.beginPath(); g.ellipse(hx, 0, 88, 54, 0, 0, K.TAU); g.fill();
      g.fillStyle = C.steel;
      g.beginPath(); g.ellipse(hx, 0, 76, 42, 0, 0, K.TAU); g.fill();
    });

    // Rational points locking onto the curve
    const pts = [
      [-295, -80], [-250, 96], [-65, -110], [20, 108], [260, -95], [305, 65], [0, -18],
    ];
    pts.forEach(([px, py], i) => {
      const pp = ob(cl((t - 0.45 - i * 0.16) / 0.3));
      if (pp <= 0.01) return;
      K.blob(g, px, py, 16 * pp, C.mustard, { border: 5 });
    });
    g.restore();

    // Finite count stamp
    const pFin = ob(cl((t - 2.1) / 0.38));
    if (pFin > 0.01) {
      K.tag(g, 'ONLY FINITELY MANY (x, y) ∈ ℚ²', 540, 800, 880, 118, C.mustard, 46, { sc: pFin, rot: -0.015 });
    }
    K.txt(g, 'PROVED BY FALTINGS (1983)', 540, 945, 38, C.grey, { a: cl((t - 2.5) / 0.4) });
  };
})();
