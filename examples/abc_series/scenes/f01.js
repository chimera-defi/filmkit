// f01: card 3 + 125 = 128 drawn on, prime-factor rows below.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2) * 3;
    const p = P(0, .5, 'outBack'); g.save(); g.translate(540, 250 + bob); g.scale(.9 + .1 * p, .9 + .1 * p); g.globalAlpha = Math.min(1, p * 2);
    K.note(g, 0, 0, 960, 230, C.mustard, { lw: 8, id: 301, rot: -.01 }); K.txt(g, '3 + 125 = 128', 0, 38, 130, C.ink); g.restore();
    const rows = [['3', '3'], ['125', '5·5·5'], ['128', '2·2·2·2·2·2·2']], fill = [C.sky, C.coral, C.green];
    rows.forEach((r, i) => { const q = P(.9 + i * .5, 1.4 + i * .5, 'outBack'); if (q < .01) return; g.save(); g.translate(540, 560 + i * 175); g.scale(q, q);
      K.note(g, 0, 0, 940, 140, fill[i], { lw: 7, id: 302 + i }); K.txt(g, r[0] + ' = ' + r[1], 0, 24, 72, C.ink); g.restore(); });
  };
})();
