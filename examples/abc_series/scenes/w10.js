// w10: a row of locked boxes, each with a short puzzle label.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w10 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, F = [C.sky, C.coral, C.mustard], L = ['xⁿ+yⁿ=zⁿ', 'curves', 'fractions'];
    for (let i = 0; i < 3; i++) { const p = P(.1 + i * .35, .6 + i * .35, 'outBack'); if (p < .01) continue; const y = 220 + i * 280 + Math.sin(t * 2 + i) * 3;
      g.save(); g.translate(540, y); g.scale(p, p); K.note(g, 0, 0, 800, 220, F[i], { lw: 8, id: 940 + i, off: 12, rot: (i - 1) * .015 }); K.txt(g, L[i], -110, 24, 74, C.ink);
      const lx = 290; K.stroke(g, [[lx - 38, -14], [lx - 38, -66], [lx, -86], [lx + 38, -66], [lx + 38, -14]], 14, C.ink, 1, 945 + i, { amp: 1 }); K.note(g, lx, 20, 110, 90, C.grey, { lw: 7, id: 950 + i }); K.blob(g, lx, 20, 12, C.ink, { lw: 3, id: 955 + i }); g.restore(); }
  };
})();
