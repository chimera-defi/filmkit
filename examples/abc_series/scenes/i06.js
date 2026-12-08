(() => { window.SCENES = window.SCENES || {};
  window.SCENES.i06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    K.arrow(g, 190, 100, 190, 960, 9, C.ink, P(0, 1.4, 'out3'), 700, { amp: 3 });
    [[2012, 300, 'Mochizuki', 'not widely accepted', C.mustard, 0, .015], [2018, 700, 'Scholze, Stix', 'gap too severe', C.coral, .5, -.015]].forEach(([yr, y, a, b, c, d, r], i) => {
      const p = P(d, d + .5, 'outBack'); if (p < .01) return; const q = Math.min(1, p * 2.5);
      K.blob(g, 190, y, 24 * p, c, { lw: 6, id: 701 + i, a: q });
      K.txt(g, String(yr), 268, y - 48, 60, C.ink, { a: q, al: 'center' });
      K.line(g, 220, y, 330, y, 6, C.ink, P(d, d + .4, 'out3'), 704 + i, { amp: 2 });
      g.save(); g.translate(690, y + bob * (i ? -1 : 1)); g.rotate(r); g.scale(.85 + .15 * p, .85 + .15 * p); g.globalAlpha = q;
      K.note(g, 0, 0, 640, 200, c, { lw: 7, id: 706 + i }); K.txt(g, a, 0, -10, 62, C.ink); K.txt(g, b, 0, 58, 62, C.ink); g.restore(); });
  };
})();
