// w02: the card shrinks to the corner; 3, 125 and 128 split into prime blobs (3; 5 x 5 x 5; seven 2s). Tag "primes".
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const card = (x, y, s, id, rot) => { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); g.font = "900 44px Inter, sans-serif"; const w = g.measureText("3 + 125 = 128").width, f = Math.min(1, 276 / w); K.txt(g, "3 + 125 = 128", 0, 16 * f, 44 * f, C.ink); g.restore(); };
    const m = P(0, .6, 'inOut3');
    card(540 + (190 - 540) * m, 560 + (85 - 560) * m, 3.3 + (1 - 3.3) * m, 800, -.02 * (1 - m));
    const rows = [[3, 400, [C.mustard], 3], [125, 620, [C.coral, C.coral, C.coral], 5], [128, 840, [0, 0, 0, 0, 0, 0, 0], 2]];
    rows.forEach(([n, y, cols, d], r) => {
      const a = P(.5 + r * .1, .8 + r * .1, 'out3');
      K.txt(g, String(n), 40, y + 24, 72, C.ink, { al: 'left', a });
      cols.forEach((c, i) => {
        const q = P(1 + r * .4 + i * (r === 2 ? .1 : .2), 1.3 + r * .4 + i * (r === 2 ? .1 : .2), 'outBack'); if (q < .01) return;
        const sp = r === 2 ? 100 : 120, x = r === 0 ? 400 : 330 + i * sp, rad = r === 2 ? 42 : 52;
        K.blob(g, x, y, rad * q, c || C.sky, { lw: 6, id: 810 + r * 10 + i }); K.txt(g, String(d), x, y + 20, 56, C.ink, { a: Math.min(1, q) });
      });
    });
    const k = P(1.9, 2.4, 'outBack'); if (k > .01) K.tag(g, 'primes', 800, 235, 300, 90, C.violet, 56, { sc: k, rot: .03, id: 840 });
  };
})();
