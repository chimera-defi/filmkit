// r08.js: Skolem's Problem (1933) — linear recurrence w_n = 2w_{n-1} - 3w_{n-2} + 2w_{n-3} hitting zero!
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r08 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, "SKOLEM'S PROBLEM  ·  1933", 540, 118, 720, 82, C.mustard, 42);

    // Recurrence formula banner
    K.note(g, 540, 240, 900, 100, C.steel, { bc: C.white, border: 8 });
    K.txt(g, 'wₙ = 2wₙ₋₁ − 3wₙ₋₂ + 2wₙ₋₃     (1, 1, 0, −1, 0, 3, 4, −1, −8)', 540, 253, 30, C.ink);

    // Recurrence plot card
    K.note(g, 540, 575, 920, 495, C.panel, { bc: C.mustard, border: 10 });
    const x0 = 140, yZero = 540, dx = 98, sy = 20;
    // Zero axis highlighted!
    K.line(g, 110, yZero, 970, yZero, 5, C.coral, 1, 0, { dash: [14, 10] });
    K.txt(g, 'ZERO LINE  (wₙ = 0)', 830, 390, 26, C.coral);

    // Verified sequence from verify_math.py: [1, 1, 0, -1, 0, 3, 4, -1, -8]
    const seq = [1, 1, 0, -1, 0, 3, 4, -1, -8];
    const pts = seq.map((v, n) => [x0 + n * dx, yZero - v * sy]);
    const lp = e3(cl((t - 0.35) / 1.8));
    K.stroke(g, pts, 7, C.sky, lp);

    seq.forEach((v, n) => {
      const dp = ob(cl((t - 0.35 - n * 0.2) / 0.28));
      if (dp <= 0) return;
      const [px, py] = pts[n];
      const isZero = v === 0;
      K.blob(g, px, py, (isZero ? 16 : 10) * dp, isZero ? C.orange : C.sky);
      const yOff = v >= 0 ? -28 : 42;
      K.txt(g, isZero ? '0!' : String(v), px, py + yOff, isZero ? 36 : 28, isZero ? C.orange : C.ink, { a: dp });
      K.txt(g, `n=${n}`, px, 795, 24, C.grey, { a: dp });
    });

    // Bottom question
    const bP = ob(cl((t - 2.4) / 0.4));
    if (bP > 0) {
      K.tag(g, 'Will wₙ EVER hit 0 again?  (Open for order ≥ 5)', 540, 915, 890, 96, C.coral, 36, { sc: 0.92 + 0.08 * bP });
    }
  };
})();
