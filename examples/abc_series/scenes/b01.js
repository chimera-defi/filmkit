// b01: two mathematicians split on the November Riemann proof (as reported by Nature via explainx). vs layout.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.b01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    K.tag(g, 'Nov proof: split', 540, 90, 640, 90, C.mustard, 60, { sc: P(0, .5, 'outBack'), id: 1400 });
    const a = P(.3, .9, 'outBack'); g.save(); g.translate(540, 330); g.scale(a, a); K.note(g, 0, 0, 800, 250, C.sky, { lw: 8, id: 1401 }); K.txt(g, 'Granville', 0, -30, 80, C.ink); K.txt(g, 'wanted a clearer write-up', 0, 62, 50, C.ink); g.restore();
    K.txt(g, 'vs', 540, 580, 90, C.orange, { a: P(1, 1.5, 'out3'), rot: -.05 });
    const b = P(1.5, 2.1, 'outBack'); g.save(); g.translate(540, 810); g.scale(b, b); K.note(g, 0, 0, 800, 250, C.green, { lw: 8, id: 1410 }); K.txt(g, 'Maynard', 0, -30, 80, C.ink); K.txt(g, 'suspects it is correct', 0, 62, 50, C.ink); g.restore();
  };
})();
