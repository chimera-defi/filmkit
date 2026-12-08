// w09: WHY CARE? scribble with a shrug stick figure.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w09 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const cp = P(0, .4, 'outBack'); g.save(); g.translate(190, 85); g.scale(.9 + .1 * cp, .9 + .1 * cp); g.globalAlpha *= Math.min(1, cp * 2); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id: 900 + 2 }); K.txt(g, '3 + 125 = 128', 0, 16, 44, C.ink); g.restore();
    const a = P(.1, .7, 'outBack'); g.save(); g.translate(540, 360); g.rotate(-.04); g.scale(.8 + .2 * a, .8 + .2 * a); g.globalAlpha *= Math.min(1, a * 2);
    K.txt(g, 'WHY', 0, -20, 190, C.ink); K.txt(g, 'CARE?', 0, 160, 190, C.ink); g.restore();
    K.line(g, 190, 575, 890, 585, 12, C.coral, P(.7, 1.3, 'out3'), 920, { amp: 4 });
    const f = P(1.1, 2, 'out3'), sh = Math.sin(P(1.9, 2.6) * Math.PI * 2) * 8 * (1 - P(2.6, 3));
    if (f > .01) { const cx = 540, hy = 620, by = 710; K.circ(g, cx, hy, 52, 9, C.ink, Math.min(1, f * 3), 921);
      K.line(g, cx, hy + 52, cx, by + 150, 10, C.ink, Math.min(1, f * 2), 922, { amp: 1 });
      K.stroke(g, [[cx, by], [cx - 100, by + 10 - sh], [cx - 130, by - 60 - sh]], 10, C.ink, f, 923, { amp: 1 });
      K.stroke(g, [[cx, by], [cx + 100, by + 10 - sh], [cx + 130, by - 60 - sh]], 10, C.ink, f, 924, { amp: 1 });
      K.line(g, cx, by + 150, cx - 60, by + 250, 10, C.ink, f, 925, { amp: 1 }); K.line(g, cx, by + 150, cx + 60, by + 250, 10, C.ink, f, 926, { amp: 1 }); }
  };
})();
