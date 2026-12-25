// w13: closing sticky.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w13 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const p = P(0, .5, 'outBack'), b = Math.sin(t * 1.8) * 4; g.save(); g.translate(540, 520 + b); g.scale(.85 + .15 * p, .85 + .15 * p); g.rotate(-.025); g.globalAlpha *= Math.min(1, p * 2);
    K.note(g, 0, 0, 860, 680, C.mustard, { lw: 9, id: 995, off: 14 }); K.line(g, -130, -320, 130, -330, 40, C.coral, 1, 996, { amp: 1 });
    ['Would, if true.', 'Computer-checked.', 'No peer review.'].forEach((s, i) => K.txt(g, s, 0, -90 + i * 150, 80, C.ink, { a: P(.4 + i * .5, .7 + i * .5, 'out3') }));
    g.restore();
  };
})();
