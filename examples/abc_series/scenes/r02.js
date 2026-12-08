// r02: why care closer. Four old puzzles named; one size limit (abc) would settle them. Would, not does.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.r02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 3;
    g.save(); g.translate(540, 110); K.note(g, 0, 0, 900, 100, C.mustard, { lw: 6, id: 920 }); K.txt(g, 'abc would give new routes to:', 0, 18, 52, C.ink); g.restore();
    [['Fermat', 'big powers', C.sky], ['Mordell', 'curves with holes', C.coral], ['Roth', 'close fractions', C.green], ['Skolem', 'on his list: does it hit 0?', C.mustard]].forEach(([a, b, c], i) => {
      const p = P(.25 + i * .45, .75 + i * .45, 'outBack'); if (p < .01) return; const q = Math.min(1, p * 2.5);
      g.save(); g.translate(540, 305 + i * 182 + bob * (i % 2 ? -1 : 1)); g.rotate((i % 2 ? .012 : -.012)); g.scale(.85 + .15 * p, .85 + .15 * p); g.globalAlpha = q;
      K.note(g, 0, 0, 900, 150, c, { lw: 7, id: 921 + i }); K.txt(g, a, 0, -10, 62, C.ink); K.txt(g, b, 0, 48, 46, C.ink); g.restore();
    });
  };
})();
