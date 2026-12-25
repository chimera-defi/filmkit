(() => { window.SCENES = window.SCENES || {};
  window.SCENES.i07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    const hp = P(0, .9, 'out3');
    g.save(); g.translate(540, 400 + bob * .5);
    K.stroke(g, [[-190, -270], [190, -270], [14, 0], [190, 270], [-190, 270], [-14, 0], [-190, -270]], 14, C.ink, hp, 710, { amp: 2 });
    K.line(g, -230, -280, 230, -280, 22, C.orange, P(0, .4, 'out3'), 711, { amp: 1 });
    K.line(g, -230, 280, 230, 280, 22, C.orange, P(0, .4, 'out3'), 712, { amp: 1 });
    g.restore();
    const f = P(.8, 4.5, 'inOut3');
    g.save(); g.translate(540, 400); g.fillStyle = C.mustard;
    g.beginPath(); g.moveTo(-170 + 120 * f, -250 + 150 * f); g.lineTo(170 - 120 * f, -250 + 150 * f); g.lineTo(0, -20 + 40 * f * 0); g.closePath(); if (f < .98) g.fill();
    const h = 200 * f; g.beginPath(); g.moveTo(-165, 255); g.lineTo(165, 255); g.lineTo(0, 255 - h); g.closePath(); g.fill();
    if (f > .02 && f < .98) K.line(g, 0, -10, 0, 255 - h, 8, C.mustard, 1, 713, { amp: 0 });
    g.restore();
    K.txt(g, 'wait', 540, 800, 120, C.ink, { a: P(.4, 1) });
    const tg = P(1.4, 2, 'outBack'); if (tg > .01) K.tag(g, 'statement match and peer review', 540, 925, 920, 90, C.green, 48, { sc: tg, rot: -.01, id: 714 });
  };
})();
