// g05: 13 splits; 3 and 7 stay prime (5 s)
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.g05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const p = P(0, .5, 'outBack'), bob = Math.sin(t * 2) * 4;
    K.blob(g, 190, 250 + bob, 110 * p, C.mustard, { lw: 8, id: 510 }); K.txt(g, '13', 190, 290 + bob, 100, C.ink, { a: p });
    K.arrow(g, 320, 250, 400, 250, 8, C.ink, P(.5, 1, 'out3'), 511, { amp: 2 });
    const s = P(1, 1.6, 'outBack'); if (s > .01) K.tag(g, '(3+2i)(3−2i)', 710, 250, 570, 130, C.sky, 62, { sc: s, rot: .01 });
    K.line(g, 80, 440, 1000, 444, 6, C.ink, P(1.8, 2.4, 'out3'), 512, { amp: 2, dash: [2, 14] });
    [[300, 3, C.green, 520], [780, 7, C.green, 530]].forEach(([x, n, col, id], i) => { const q = P(2.2 + i * .3, 2.8 + i * .3, 'outBack'); if (q < .01) return;
      K.blob(g, x, 680 + Math.sin(t * 2 + i) * 4, 130 * q, C.mustard, { lw: 9, id }); K.txt(g, String(n), x, 745, 190, C.ink, { a: q });
      K.check(g, x + 110, 560, 40, 14, C.green, P(3.2 + i * .3, 3.7 + i * .3, 'out3'), id + 1); });
    const k = P(3.6, 4.2, 'outBack'); if (k > .01) K.tag(g, 'stay prime', 540, 890, 560, 100, C.green, 64, { sc: k, rot: -.01 });
  };
})();
