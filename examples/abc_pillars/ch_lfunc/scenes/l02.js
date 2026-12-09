// l02.js: Rung 1 — ζ(s) over ℚ (November certified RH): critical strip & zeros snapping onto Re(s) = 1/2.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l02 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.dust(g, t, 40);

    K.tag(g, 'RUNG 1  ·  RIEMANN ZETA ζ(s)', 540, 118, 820, 82, C.cobalt, 42, { border: 10 });

    // Critical strip backdrop
    K.note(g, 540, 480, 760, 515, '#131826', { bc: C.sky, border: 9, r: 24 });
    // Shaded strip 0 < Re(s) < 1
    g.fillStyle = 'rgba(31,67,201,0.22)';
    g.fillRect(320, 232, 440, 495);

    // Strip edges Re=0, Re=1
    K.line(g, 320, 238, 320, 722, 5, C.grey, 1, 1, { dash: [10, 12] });
    K.line(g, 760, 238, 760, 722, 5, C.grey, 1, 2, { dash: [10, 12] });
    K.txt(g, '0', 320, 804, 38, C.grey);
    K.txt(g, '1', 760, 804, 38, C.grey);

    // Critical line Re(s) = 1/2
    K.line(g, 540, 235, 540, 725, 11, C.mustard, e3(cl(t / 0.5)), 3, { dash: [22, 16] });
    K.txt(g, 'Re(s) = ½', 540, 806, 42, C.mustard);

    // Zeros gliding onto Re(s) = 1/2
    const zeros = [
      { y: 290, dx: -165, t0: 0.3 },
      { y: 382, dx: 150,  t0: 0.65 },
      { y: 474, dx: -140, t0: 1.0 },
      { y: 566, dx: 160,  t0: 1.35 },
      { y: 658, dx: -130, t0: 1.7 },
    ];
    zeros.forEach((z, i) => {
      const p = e3(cl((t - z.t0) / 0.55));
      const x = FK.lerp(540 + z.dx, 540, p);
      const snapped = p >= 0.99;
      K.blob(g, x, z.y, 18, snapped ? C.orange : C.sky, { border: 5 });
      if (snapped) {
        const age = cl((t - z.t0 - 0.55) / 0.4);
        if (age < 1) K.ring(g, 540, z.y, 20 + 38 * age, 5, C.mustard, 1 - age);
      }
    });

    const pBot = ob(cl((t - 2.3) / 0.38));
    if (pBot > 0.01) {
      K.tag(g, 'NOV: RH OVER ℚ CERTIFIED', 540, 925, 760, 88, C.paper, 40, { sc: pBot, border: 9 });
    }
  };
})();
