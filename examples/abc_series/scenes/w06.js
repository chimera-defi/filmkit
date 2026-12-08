// w06: two bars on a baseline: kinds 30 (small) vs answer 128 (tall), orange "!" between.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const card = (x, y, s, id, rot) => { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); g.font = "900 44px Inter, sans-serif"; const w = g.measureText("3 + 125 = 128").width, f = Math.min(1, 276 / w); K.txt(g, "3 + 125 = 128", 0, 16 * f, 44 * f, C.ink); g.restore(); };
    card(190, 85, 1, 800, 0);
    const B = 900;
    K.line(g, 60, B, 1020, B, 9, C.ink, P(0, .4, 'out3'), 870, { amp: 2 });
    [[30, 141, C.sky, 300, 'kinds'], [128, 600, C.coral, 780, 'sum']].forEach(([n, h, c, x, lab], i) => {
      const q = P(.3 + i * .5, .9 + i * .5, 'out3'), hh = h * q; if (hh > 4) K.note(g, x, B - hh / 2 - 5, 260, hh, c, { lw: 7, id: 871 + i });
      if (q > .6) { const a = Math.min(1, (q - .6) / .4); K.txt(g, String(n), x, B - hh - 24, 96, C.ink, { a }); }
      K.txt(g, lab, x, B + 80, 56, C.ink);
    });
    const e = P(1.6, 2.1, 'outBack'); if (e > .01) K.txt(g, '!', 540, 560, 300, C.orange, { sc: e, rot: .08 });
  };
})();
