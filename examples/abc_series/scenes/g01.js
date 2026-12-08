// g01: whole numbers 1..8 as dots on a drawn line (5 s)
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.g01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const Y = 560, bob = Math.sin(t * 2) * 4;
    K.arrow(g, 60, Y, 1030, Y, 9, C.ink, P(0, 1.2, 'out3'), 400, { amp: 3 });
    for (let i = 0; i < 8; i++) { const x = 130 + i * 112, p = P(.5 + i * .22, .9 + i * .22, 'outBack'); if (p < .01) continue;
      K.blob(g, x, Y - 70 + (i === 7 ? bob : 0) * 0, 38 * p, [C.mustard, C.sky, C.coral, C.green][i % 4], { lw: 6, id: 410 + i });
      K.txt(g, String(i + 1), x, Y + 90, 64, C.ink, { a: p }); }
    K.txt(g, '1, 2, 3, ...', 540, 250, 96, C.ink, { a: P(.2, .8, 'out3'), rot: -.02 });
    K.txt(g, 'the numbers we count with', 540, 800, 56, C.ink, { a: P(3, 3.6, 'out3') });
  };
})();
