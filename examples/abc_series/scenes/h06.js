// h06: four 'if' notes turn into check marks, tagged WOULD (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.h06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const F = [C.mustard, C.sky, C.coral, C.green];
    for (let i = 0; i < 4; i++) { const p = P(.1 + i * .15, .5 + i * .15, 'outBack'), y = 240 + i * 175, ck = P(1.6 + i * .5, 2.1 + i * .5, 'outBack'); if (p <= .01) continue;
      g.save(); g.translate(500, y + Math.sin(t * 2 + i) * 3); g.scale(p, p); g.rotate(i % 2 ? .012 : -.012);
      K.note(g, 0, 0, 720, 140, F[i], { lw: 7, id: 630 + i }); K.txt(g, 'if ... then ...', 0, 24, 62, C.ink, { a: 1 - ck * .12 }); g.restore();
      K.blob(g, 900, y, 56 * Math.min(1, ck * 3), C.white, { lw: 6, id: 640 + i, a: Math.min(1, ck * 3) }); K.check(g, 900, y + 4, 34, 14, C.green, ck, 650 + i); }
    const k = P(3.8, 4.4, 'outBack'); if (k > .01) K.tag(g, 'WOULD', 540, 940, 420, 100, C.orange, 70, { sc: k, rot: -.03 });
  };
})();
