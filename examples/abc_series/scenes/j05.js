// j05: tall stack of files with green check, labels.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.j05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C; const card = (x, y, s, id) => { g.save(); g.translate(x, y); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); K.txt(g, "3 + 125 = 128", 0, 16, 40, C.ink); g.restore(); }; card(190, 85, 1, 1 + 0); 
    for (let i = 0; i < 9; i++) { const q = P(.1 + i * .17, .4 + i * .17, 'outBack'); if (q < .01) continue; const y = 800 - i * 62; g.save(); g.translate(540, y + (1 - q) * -60); g.rotate(((i * 5) % 7 - 3) * .008);
      K.note(g, 0, 0, 420, 56, [C.sky, C.white, C.mustard][i % 3], { lw: 6, id: 1100 + i, off: 6 }); g.restore(); }
    const c = P(1.9, 2.4, 'outBack'); if (c > .01) { g.save(); g.translate(540, 290); g.scale(c, c); K.blob(g, 0, 0, 100, C.green, { lw: 9, id: 1120 }); K.check(g, 0, 0, 52, 18, C.white, 1, 1121); g.restore(); }
    K.txt(g, 'Lean + Mathlib:', 540, 920, 62, C.ink, { a: P(2.3, 2.8, 'out3') }); K.txt(g, 'certified', 540, 990, 72, C.green, { a: P(2.5, 3, 'out3') });
    K.tag(g, 'Riemann, Nov', 800, 200, 420, 80, C.violet, 50, { sc: P(3, 3.5, 'outBack'), rot: .03, id: 1130 });
  };
})();
