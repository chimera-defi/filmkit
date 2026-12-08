// w03: same blob rows, one 2, one 3, one 5 circled in coral; tag "3 kinds".
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const card = (x, y, s, id, rot) => { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); g.font = "900 44px Inter, sans-serif"; const w = g.measureText("3 + 125 = 128").width, f = Math.min(1, 276 / w); K.txt(g, "3 + 125 = 128", 0, 16 * f, 44 * f, C.ink); g.restore(); };
    card(190, 85, 1, 800, 0);
    const rows = [[3, 400, [C.mustard], 3], [125, 620, [C.coral, C.coral, C.coral], 5], [128, 840, [0, 0, 0, 0, 0, 0, 0], 2]];
    rows.forEach(([n, y, cols, d], r) => {
      K.txt(g, String(n), 40, y + 24, 72, C.ink, { al: 'left' });
      cols.forEach((c, i) => { const sp = r === 2 ? 100 : 120, x = r === 0 ? 400 : 330 + i * sp, rad = r === 2 ? 42 : 52;
        K.blob(g, x, y, rad, c || C.sky, { lw: 6, id: 810 + r * 10 + i }); K.txt(g, String(d), x, y + 20, 56, C.ink); });
      const x0 = r === 0 ? 400 : 330, rad = r === 2 ? 58 : 68;
      K.circ(g, x0, y, rad, 11, C.orange, P(.3 + r * .4, .75 + r * .4, 'out3'), 830 + r);
    });
    const k = P(1.7, 2.2, 'outBack'); if (k > .01) K.tag(g, '3 kinds', 800, 235, 300, 90, C.orange, 56, { sc: k, rot: .03, id: 835 });
  };
})();
