(() => { window.SCENES = window.SCENES || {};
  window.SCENES.i02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    const dp = P(0, .6, 'outBack');
    g.save(); g.translate(540, 400 + bob); g.scale(dp, dp); g.rotate(-.02);
    K.note(g, 0, 0, 520, 560, C.white, { lw: 7, id: 610 });
    K.txt(g, 'proof', 0, 20, 100, C.ink);
    [-170, -120].forEach((y, i) => K.line(g, -180, y, 180 - i * 60, y, 10, C.grey, P(.4 + i * .2, 1, 'out3'), 611 + i, { amp: 2 }));
    [190, 240].forEach((y, i) => K.line(g, -180, y, 140 - i * 70, y, 10, C.grey, P(.6 + i * .2, 1.2, 'out3'), 613 + i, { amp: 2 }));
    g.restore();
    const o = P(.9, 1.8, 'inOut3');
    K.rect(g, 540, 400, 600, 640, 9, C.orange, o, 615, { dash: [34, 22], amp: 2 });
    const a = P(1.8, 2.4, 'outBack'); if (a > .01) K.tag(g, 'posted 14 Dec', 540, 790, 460, 100, C.mustard, 58, { sc: a, rot: -.02, id: 616 });
    const b = P(2.6, 3.2, 'outBack');
    if (b > .01) { K.rect(g, 540, 910, 560, 100, 8, C.ink, b, 617, { dash: [20, 16] }); K.txt(g, 'check passed', 540, 932, 64, C.ink, { a: b }); }
  };
})();
