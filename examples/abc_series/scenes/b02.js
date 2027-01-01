// b02: Association for Human Mathematics objection to the November proof (reported by The Next Web).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.b02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 3;
    K.tag(g, 'Association for Human Mathematics', 540, 100, 940, 90, C.coral, 48, { sc: P(0, .5, 'outBack'), id: 1420 });
    const a = P(.4, 1, 'outBack'); g.save(); g.translate(540, 400 + bob); g.rotate(-.015); g.scale(a, a); K.note(g, 0, 0, 860, 300, C.white, { lw: 8, id: 1421 });
    K.txt(g, 'technical validity', 0, -70, 62, C.ink); K.txt(g, 'above clarity', 0, 0, 62, C.ink); K.txt(g, 'and understanding', 0, 70, 62, C.ink); g.restore();
    const b = P(1.6, 2.2, 'outBack'); g.save(); g.translate(540, 780 - 0); g.scale(b, b); K.note(g, 0, 0, 860, 230, C.mustard, { lw: 8, id: 1430 });
    K.txt(g, 'Their ask:', 0, -40, 60, C.ink); K.txt(g, 'keep research free of AI', 0, 40, 56, C.ink); g.restore();
  };
})();
