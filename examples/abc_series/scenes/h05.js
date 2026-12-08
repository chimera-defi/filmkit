// h05: a row of dots, a '0?' box at the end (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.h05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const Y = 600, v = [-1, 1, 2, 4, -3, 6, 3];
    K.arrow(g, 60, Y, 1020, Y, 8, C.ink, P(0, .9, 'out3'), 600, { amp: 2 });
    v.forEach((n, i) => { const p = P(.4 + i * .3, .8 + i * .3, 'outBack'), x = 130 + i * 118; if (p > .01) K.blob(g, x, Y - n * 52, 24 * p, [C.mustard, C.sky, C.coral][i % 3], { lw: 6, id: 601 + i }); });
    K.txt(g, 'one after another', 540, 200, 70, C.ink, { a: P(.8, 1.4, 'out3') });
    const b = P(2.8, 3.5, 'outBack'); if (b > .01) { g.save(); g.translate(540, 840 + Math.sin(t * 2) * 4); g.scale(b, b); g.rotate(-.02); K.note(g, 0, 0, 380, 190, C.orange, { lw: 8, id: 620 }); K.txt(g, '0 ?', 0, 30, 120, C.ink); g.restore(); }
    K.arrow(g, 640, 740, 840, Y + 10, 8, C.ink, P(3.3, 4, 'out3'), 621, { amp: 2 });
  };
})();
