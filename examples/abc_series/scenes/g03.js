// g03: plane grid with dots, 2+3i highlighted (5 s)
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.g03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const OX = 200, OY = 860, U = 130, X = (a) => OX + a * U, Y = (b) => OY - b * U;
    K.arrow(g, 100, OY, 1010, OY, 8, C.ink, P(0, .9, 'out3'), 430, { amp: 2 });
    K.arrow(g, OX, OY + 50, OX, 130, 8, C.ink, P(.2, 1.1, 'out3'), 440, { amp: 2 });
    for (let a = 1; a <= 6; a++) K.line(g, X(a), OY - 14, X(a), OY + 14, 5, C.ink, P(.6, 1, 'out3'), 450 + a, { amp: 0 });
    [[1, 1], [4, 1], [3, 3], [5, 2], [1, 4], [4, 4]].forEach(([a, b], i) => { const p = P(.9 + i * .15, 1.3 + i * .15, 'outBack'); if (p > .01) K.blob(g, X(a), Y(b), 24 * p, C.grey, { lw: 5, id: 460 + i }); });
    const h = P(2, 2.6, 'outBack'), bob = Math.sin(t * 2.4) * 4;
    if (h > .01) { K.line(g, X(2), OY, X(2), Y(3), 5, C.coral, h, 470, { amp: 1, dash: [2, 14] }); K.line(g, OX, Y(3), X(2), Y(3), 5, C.coral, h, 471, { amp: 1, dash: [2, 14] });
      K.blob(g, X(2), Y(3) + bob, 40 * h, C.mustard, { lw: 8, id: 472 });
      K.tag(g, '2 + 3i', X(2) + 270, Y(3) - 110, 280, 100, C.mustard, 64, { sc: P(2.6, 3.2, 'outBack'), rot: -.03 }); }
  };
})();
