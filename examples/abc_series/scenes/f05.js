// f05: 234 big counter, of 136,785,886 sums.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, p = P(0, .6, 'outBack'), bob = Math.sin(t * 2) * 4;
    g.save(); g.translate(540, 320 + bob); g.scale(p, p); K.note(g, 0, 0, 800, 380, C.mustard, { lw: 9, id: 351, rot: -.015 }); K.txt(g, '234', 0, 105, 270, C.ink); g.restore();
    const a = P(1, 1.5, 'out3'); K.txt(g, 'of', 540, 640, 64, C.ink, { a }); K.txt(g, '136,785,886 sums', 540, 740, 86, C.ink, { a });
    K.txt(g, 'c up to 30,000', 540, 840, 64, C.ink, { a: P(1.8, 2.3, 'out3') });
    const k = P(2.6, 3.1, 'outBack'); if (k > .01) K.tag(g, 'ours', 540, 940, 260, 90, C.coral, 60, { sc: k, rot: .02, id: 352 });
  };
})();
