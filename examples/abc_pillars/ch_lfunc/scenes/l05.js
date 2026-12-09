// l05.js: Artin Holomorphy — sweeping away rogue poles from non-trivial Artin L-functions.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l05 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.dust(g, t, 40);

    K.tag(g, 'ARTIN HOLOMORPHY CONJECTURE', 540, 118, 860, 84, C.mustard, 42, { border: 10 });

    // Complex plane card
    K.note(g, 540, 495, 860, 530, '#141722', { bc: C.mustard, border: 10, r: 24 });
    // Axes
    K.line(g, 140, 495, 940, 495, 5, C.grey, 1, 1);
    K.line(g, 540, 255, 540, 735, 5, C.grey, 1, 2);
    K.txt(g, 'ℂ-plane', 845, 295, 34, C.grey);

    // Sweeper bar clearing rogue poles across the plane
    const sweep = e3(cl((t - 1.0) / 1.4));
    const sx = 150 + sweep * 780;

    // Rogue pole markers (red X) that disappear as the sweeper passes them
    const poles = [
      { x: 270, y: 365 }, { x: 410, y: 615 }, { x: 650, y: 345 }, { x: 780, y: 580 }, { x: 340, y: 455 },
    ];
    poles.forEach((p, i) => {
      const cleared = sx > p.x + 15;
      if (!cleared) {
        K.blob(g, p.x, p.y, 26, C.coral, { border: 5 });
        K.cross(g, p.x, p.y, 13, 6, C.dark, 1, 10 + i);
      } else {
        K.ring(g, p.x, p.y, 28, 5, C.green, 0.7);
        K.txt(g, '✓', p.x, p.y + 12, 34, C.green);
      }
    });

    if (t >= 0.95 && t <= 2.65) {
      K.line(g, sx, 250, sx, 740, 10, C.green, 1);
    }

    // Badge once swept
    const pDone = ob(cl((t - 2.3) / 0.38));
    if (pDone > 0.01) {
      K.tag(g, 'ENTIRE EVERYWHERE  ·  NO ROGUE POLES', 540, 705, 760, 78, C.green, 34, { sc: pDone, border: 7 });
    }

    const pFile = ob(cl((t - 2.7) / 0.35));
    if (pFile > 0.01) {
      K.tag(g, 'ArtinHolomorphy.lean', 540, 895, 620, 88, C.steel, 42, { sc: pFile, bc: C.mustard, border: 9, tc: C.mustard, f: 'monospace' });
    }
  };
})();
