// z02: eight different padlocks, each with a "?" (5 s). Number puzzles, each its own lock.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, F = [C.sky, C.mustard, C.coral, C.green, C.violet, C.orange, C.cobalt, C.sky];
    for (let i = 0; i < 8; i++) { const x = 195 + (i % 4) * 230, y = 330 + Math.floor(i / 4) * 360, p = P(.15 + i * .22, .6 + i * .22, 'outBack'); if (p <= .01) continue;
      const w = 130 + (i * 37 % 40), h = 120 + (i * 53 % 30), wob = Math.sin(t * 3 + i * 1.7) * .05 * P(1.9, 2.4, 'out3');
      g.save(); g.translate(x, y); g.rotate(wob); g.scale(p, p);
      K.stroke(g, [[-w * .32, -h / 2], [-w * .32, -h / 2 - 50], [-w * .1, -h / 2 - 82], [w * .1, -h / 2 - 82], [w * .32, -h / 2 - 50], [w * .32, -h / 2]], 14, C.ink, 1, 70 + i, { amp: 1.5 });
      K.note(g, 0, 0, w, h, F[i], { lw: 7, id: 71 + i });
      K.txt(g, '?', 0, 22, 78, K.ink(F[i])); g.restore(); }
    K.txt(g, 'so far, mostly one key each', 540, 900, 52, C.ink, { a: P(2.4, 3, 'out3') });
  };
})();
