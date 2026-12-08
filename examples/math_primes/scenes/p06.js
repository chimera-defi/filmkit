// p06.js: The ABC hook — bar showdown: rad = 210 vs c = 4375 (21× smaller).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.p06 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.txt(g, '1 + 4374 = 4375', 540, 95, 76, C.ink);

    const B = 915;
    const bp = e3(cl((t + 0.25) / 1.1));
    K.line(g, 80, B, 1000, B, 8, C.ink);

    // Left bar: rad(abc) = 210 (height to scale: 210/4375 * 740 ≈ 36px)
    const hRad = 36 * bp;
    g.fillStyle = C.sky;
    g.fillRect(120, B - hRad, 175, hRad);
    K.txt(g, 'rad(abc) = 210', 225, B - 56, 38, C.sky);
    K.txt(g, '2 · 3 · 5 · 7', 208, B + 52, 34, C.grey);

    // Right bar: c = 4375 (height 740px)
    const hC = 740 * bp;
    g.fillStyle = C.coral;
    g.fillRect(805, B - hC, 175, hC);
    K.txt(g, 'c = 4375', 892, B - hC - 26, 46, C.coral);

    // Center callout stack (x = 500, cleanly between x=295 and x=805)
    const p1 = ob(cl((t - 0.7) / 0.35));
    if (p1 > 0.02) {
      K.tag(g, '21× smaller', 495, 355, 450, 128, C.orange, 66, { sc: p1 });
    }
    const p2 = ob(cl((t - 1.55) / 0.35));
    if (p2 > 0.02) {
      K.tag(g, '4375 / 210 = 20.8', 495, 520, 450, 96, C.mustard, 46, { sc: p2 });
    }
    const p3 = ob(cl((t - 2.35) / 0.35));
    if (p3 > 0.02) {
      K.note(g, 495, 705, 470, 165, C.cobalt, { sc: p3 });
      K.txt(g, 'Why mathematicians', 495, 688, 37, C.white, { sc: p3 });
      K.txt(g, 'chase the abc puzzle', 495, 742, 37, C.white, { sc: p3 });
    }
  };
})();
