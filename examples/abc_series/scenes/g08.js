// g08: same card over three number systems (5 s)
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.g08 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const k = P(0, .6, 'outBack');
    if (k > .01) { g.save(); g.translate(540, 250); g.scale(k, k); K.note(g, 0, 0, 800, 200, C.mustard, { lw: 8, id: 570 }); K.txt(g, 'a + b = c', 0, 36, 110, C.ink); g.restore(); }
    const I = [[190, 'whole', '1, 2, 3', C.sky], [540, 'with i', '2 + 3i', C.coral], [890, 'others', '. . .', C.green]];
    I.forEach(([x, lab, ex, col], i) => { const q = P(1 + i * .5, 1.6 + i * .5, 'outBack'); if (q < .01) return;
      K.line(g, 540, 360, x, 520, 6, C.ink, q, 580 + i, { amp: 2, dash: [2, 14] });
      g.save(); g.translate(x, 700 + Math.sin(t * 2 + i) * 4); g.scale(q, q); g.rotate((i - 1) * .03);
      K.note(g, 0, 0, 300, 300, col, { lw: 8, id: 590 + i }); K.txt(g, ex, 0, 20, ex.length > 6 ? 62 : 72, C.ink); g.restore();
      K.txt(g, lab, x, 915, 64, C.ink, { a: q }); });
  };
})();
