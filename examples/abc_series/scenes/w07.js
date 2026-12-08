// w07: the usual case: 5 + 8 = 13 card, bars 13 vs kinds 5 x 2 x 13 = 130 (taller), green check.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const card = (x, y, s, id, rot) => { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); g.font = "900 44px Inter, sans-serif"; const w = g.measureText("3 + 125 = 128").width, f = Math.min(1, 276 / w); K.txt(g, "3 + 125 = 128", 0, 16 * f, 44 * f, C.ink); g.restore(); };
    card(190, 85, 1, 800, 0);
    const c2 = P(0, .5, 'outBack'); if (c2 > .01) { g.save(); g.translate(540, 260); g.scale(c2, c2); g.rotate(.02); K.note(g, 0, 0, 560, 130, C.white, { lw: 7, id: 880 }); K.txt(g, '5 + 8 = 13', 0, 28, 84, C.ink); g.restore(); }
    const B = 930;
    K.line(g, 60, B, 1020, B, 9, C.ink, P(.3, .6, 'out3'), 881, { amp: 2 });
    [[13, 52, C.coral, 300, '13'], [130, 494, C.sky, 780, '5x2x13']].forEach(([n, h, c, x, lab], i) => {
      const q = P(.6 + i * .5, 1.2 + i * .5, 'out3'), hh = h * q; if (hh > 4) K.note(g, x, B - hh / 2 - 5, 260, hh, c, { lw: 7, id: 882 + i });
      if (q > .6) K.txt(g, String(n), x, B - hh - 24, 90, C.ink, { a: Math.min(1, (q - .6) / .4) });
      K.txt(g, lab, x, B + 70, 56, C.ink);
    });
    K.check(g, 540, 640, 80, 22, C.green, P(1.8, 2.4, 'out3'), 890);
  };
})();
