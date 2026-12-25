// h08: closing sticky note, 'Would. Claimed. Computer-checked. No peer review.' (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.h08 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const p = P(0, .7, 'outBack'), b = Math.sin(t * 1.8) * 4; g.save(); g.translate(540, 520 + b); g.scale(.85 + .15 * p, .85 + .15 * p); g.rotate(-.025); g.globalAlpha *= Math.min(1, p * 2);
    K.note(g, 0, 0, 840, 700, C.mustard, { lw: 9, id: 680, off: 14 });
    K.line(g, -130, -330, 130, -340, 40, C.coral, 1, 681, { amp: 1 });
    ['Would.', 'Claimed.', 'Computer-checked.', 'No peer review.'].forEach((s, i) => K.txt(g, s, 0, -160 + i * 120, 82, C.ink, { a: P(.6 + i * .5, 1 + i * .5, 'out3') }));
    g.restore();
    K.line(g, 190, 960, 890, 960, 9, C.ink, P(2.6, 3.4, 'out3'), 682, { amp: 3 });
  };
})();
