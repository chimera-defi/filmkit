// h04: two fractions closing in on a line point; a 'limit' ruler (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.h04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const Y = 560, T = 540; K.arrow(g, 60, Y, 1020, Y, 9, C.ink, P(0, 1, 'out3'), 580, { amp: 3 });
    K.line(g, T, Y - 60, T, Y + 60, 10, C.ink, P(.4, .9, 'out3'), 581, { amp: 1.5 });
    const m = P(.8, 3.2, 'inOut3'), ax = 160 + (T - 160 - 120) * m, bx = 920 - (920 - T - 120) * m, bob = Math.sin(t * 2) * 3;
    [[ax, 'p/q', C.mustard, 582], [bx, 'r/s', C.green, 584]].forEach(([x, s, c, id], i) => { if (t < .5 + i * .2) return;
      K.blob(g, x, Y, 30, c, { lw: 6, id }); K.line(g, x, Y - 32, x, 400 + bob, 6, C.ink, 1, id + 1, { amp: 1.5 }); K.tag(g, s, x, 340 + bob, 220, 110, c, 70, { id: id + 10 }); });
    K.txt(g, 'closer and closer', 540, 190, 70, C.ink, { a: P(1, 1.6, 'out3') });
    const rp = P(3.2, 4, 'out3'); if (rp > .01) { K.line(g, T - 150, 760, T + 150, 760, 12, C.ink, rp, 590, { amp: 1 });
      for (let i = 0; i <= 6; i++) K.line(g, T - 150 + i * 50, 760, T - 150 + i * 50, i % 2 ? 790 : 810, 6, C.ink, rp, 591 + i, { amp: 0 });
      K.tag(g, 'limit', 540, 900, 380, 100, C.orange, 64, { sc: Math.min(1, rp * 1.3), rot: .015 }); }
  };
})();
