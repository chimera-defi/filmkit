// w14: forward arrow to a Part 1 door tag; the corner card returns.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w14 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const cp = P(0, .4, 'outBack'); g.save(); g.translate(190, 85); g.scale(.9 + .1 * cp, .9 + .1 * cp); g.globalAlpha *= Math.min(1, cp * 2); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id: 900 + 3 }); K.txt(g, '3 + 125 = 128', 0, 16, 44, C.ink); g.restore();
    K.arrow(g, 120, 560, 520, 560, 14, C.ink, P(0, .8, 'out3'), 930, { amp: 3 });
    const d = P(.6, 1.3, 'outBack'), bob = Math.sin(t * 2.2) * 4;
    if (d > .01) { g.save(); g.translate(740, 560 + bob); g.scale(d, d);
      K.note(g, 0, 0, 340, 460, C.sky, { lw: 9, id: 931, off: 12 }); K.rect(g, 0, 40, 220, 340, 7, C.ink, 1, 932, { amp: 2 }); K.blob(g, 70, 50, 14, C.mustard, { lw: 5, id: 933 });
      K.tag(g, 'Part 1', 0, -150, 280, 100, C.mustard, 68, { id: 934, rot: -.03 }); g.restore(); }
  };
})();
