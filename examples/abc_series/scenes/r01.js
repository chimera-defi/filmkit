// r01: recap opener. The one example: 3 + 125 = 128, rad 30 vs c 128, "abc: c stays near rad".
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.r01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    g.save(); g.translate(540, 95); g.rotate(-.01); K.note(g, 0, 0, 620, 100, C.mustard, { lw: 6, id: 900 }); K.txt(g, '3 + 125 = 128', 0, 20, 62, C.ink); g.restore();
    const B = 790;
    K.line(g, 60, B, 1020, B, 9, C.ink, P(0, .4, 'out3'), 901, { amp: 2 });
    [[30, 140, C.sky, 300, 'rad = 30', '2 x 3 x 5'], [128, 500, C.coral, 780, 'c = 128', 'the answer']].forEach(([n, h, c, x, lab, sub], i) => {
      const q = P(.3 + i * .5, .9 + i * .5, 'out3'), hh = h * q; if (hh > 4) K.note(g, x, B - hh / 2 - 5, 260, hh, c, { lw: 7, id: 902 + i });
      if (q > .6) { const a = Math.min(1, (q - .6) / .4); K.txt(g, String(n), x, B - hh - 24, 96, C.ink, { a }); }
      K.txt(g, lab, x, B + 65, 54, C.ink); K.txt(g, sub, x, B + 122, 44, C.ink);
    });
    const e = P(1.7, 2.3, 'outBack');
    if (e > .01) { g.save(); g.translate(275, 410); g.rotate(-.02); g.scale(e, e); K.note(g, 0, 0, 470, 230, C.white, { lw: 7, id: 910 }); K.txt(g, 'abc claim:', 0, -48, 54, C.ink); K.txt(g, 'c cannot go far', 0, 16, 52, C.ink); K.txt(g, 'past rad', 0, 76, 52, C.ink); g.restore(); }
  };
})();
