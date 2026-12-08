// j07: vertical pair of cards with vs.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.j07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C; const card = (x, y, s, id) => { g.save(); g.translate(x, y); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); K.txt(g, "3 + 125 = 128", 0, 16, 40, C.ink); g.restore(); }; card(190, 85, 1, 1 + 0); 
    const a = P(.2, .8, 'outBack'); g.save(); g.translate(540, 300); g.scale(a, a); K.note(g, 0, 0, 760, 220, C.mustard, { lw: 8, id: 1301 }); K.txt(g, '2012', 0, -20, 96, C.ink); K.txt(g, 'Mochizuki', 0, 70, 70, C.ink); g.restore();
    K.txt(g, 'vs', 540, 560, 90, C.orange, { a: P(1, 1.5, 'out3'), rot: -.05 });
    const b = P(1.5, 2.1, 'outBack'); g.save(); g.translate(540, 770); g.scale(b, b); K.note(g, 0, 0, 760, 220, C.sky, { lw: 8, id: 1310 }); K.txt(g, '2018', 0, -20, 96, C.ink); K.txt(g, 'Scholze, Stix', 0, 70, 70, C.ink); g.restore();
    K.tag(g, 'critics: no proof', 540, 960, 520, 90, C.coral, 64, { sc: P(2.7, 3.2, 'outBack'), rot: .02, id: 1320 });
  };
})();
