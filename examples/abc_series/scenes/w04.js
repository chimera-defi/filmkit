// w04: three big blobs 2 (sky), 3 (mustard), 5 (coral) pop in side by side; tag "3 kinds".
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const card = (x, y, s, id, rot) => { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); g.font = "900 44px Inter, sans-serif"; const w = g.measureText("3 + 125 = 128").width, f = Math.min(1, 276 / w); K.txt(g, "3 + 125 = 128", 0, 16 * f, 44 * f, C.ink); g.restore(); };
    card(190, 85, 1, 800, 0);
    [[2, C.sky, 210], [3, C.mustard, 540], [5, C.coral, 870]].forEach(([d, c, x], i) => {
      const q = P(.15 + i * .25, .65 + i * .25, 'outBack'); if (q < .01) return; const bob = Math.sin(t * 2.2 + i * 2) * 5;
      K.blob(g, x, 560 + bob, 135 * q, c, { lw: 8, id: 850 + i }); K.txt(g, String(d), x, 560 + bob + 55 * q, 160, C.ink, { a: Math.min(1, q) });
    });
    const k = P(1.5, 2, 'outBack'); if (k > .01) K.tag(g, '3 kinds', 540, 900, 380, 100, C.violet, 64, { sc: k, rot: -.02, id: 856 });
  };
})();
