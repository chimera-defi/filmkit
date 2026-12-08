// w05: the three blobs slide together, x signs draw, then "= 30" pops with a highlighter.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const card = (x, y, s, id, rot) => { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); g.font = "900 44px Inter, sans-serif"; const w = g.measureText("3 + 125 = 128").width, f = Math.min(1, 276 / w); K.txt(g, "3 + 125 = 128", 0, 16 * f, 44 * f, C.ink); g.restore(); };
    card(190, 85, 1, 800, 0);
    const m = P(.2, 1, 'inOut3'), L = (a, b) => a + (b - a) * m;
    [[2, C.sky, 210, 240], [3, C.mustard, 540, 540], [5, C.coral, 870, 840]].forEach(([d, c, x0, x1], i) => {
      const x = L(x0, x1), r = L(135, 90);
      K.blob(g, x, 480, r, c, { lw: 8, id: 850 + i }); K.txt(g, String(d), x, 480 + r * .4, L(160, 110), C.ink);
    });
    [390, 690].forEach((x, i) => { const q = P(.9 + i * .2, 1.2 + i * .2, 'outBack'); if (q > .01) K.cross(g, x, 480, 26 * q, 12, C.ink, 1, 860 + i * 3); });
    K.hl(g, 540, 800, 700, 220, C.mustard, P(1.5, 2, 'out3'), .6);
    const q = P(1.5, 2, 'outBack'); if (q > .01) K.txt(g, '= 30', 540, 880, 240, C.ink, { sc: q, rot: -.02 });
  };
})();
