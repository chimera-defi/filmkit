// e19: the claim states a bound: solutions end before a flag; search up to it, done (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e19 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, y = 520, X0 = 90, X1 = 990;
    K.arrow(g, X0, y, X1, y, 10, C.ink, P(0, .8, 'out3'), 170);
    for (let i = 0; i < 14; i++) K.line(g, X0 + 60 + i * 62, y - 16, X0 + 60 + i * 62, y + 16, 5, C.ink, P(.1 + i * .04, .3 + i * .04, 'out3'), 171 + i, { amp: 1 });
    [[150, 0], [270, 1], [330, 2], [560, 3], [700, 4]].forEach(([x, i]) => { const p = P(.8 + i * .2, 1.2 + i * .2, 'outBack'); if (p > .01) K.blob(g, x + 5, y - 52, 24 * p, C.orange, { id: 190 + i }); });
    const fx = 810, f = P(2.1, 2.7, 'out3'); K.line(g, fx, y, fx, y - 250 * f, 10, C.ink, 1, 200); const fl = P(2.5, 3, 'outBack'); if (fl > .01) { g.save(); g.translate(fx, y - 250); g.scale(fl, fl); g.fillStyle = C.green; g.beginPath(); g.moveTo(0, 0); g.lineTo(190, 45); g.lineTo(0, 90); g.closePath(); g.fill(); K.stroke(g, [[0, 0], [190, 45], [0, 90], [0, 0]], 7, C.ink, 1, 201, { amp: 1.5 }); g.restore(); K.txt(g, 'bound', fx + 95, y - 275, 70, C.ink, { a: fl }); }
    const br = P(3, 3.6, 'out3'); K.stroke(g, [[X0 + 20, y + 70], [X0 + 20, y + 100], [fx, y + 100], [fx, y + 70]], 9, C.cobalt, br, 202, { amp: 2 });
    K.txt(g, 'search only this far', 450, y + 190, 68, C.cobalt, { a: br });
    const d = P(3.7, 4.3, 'outBack'); if (d > .01) K.tag(g, 'then you are done', 540, 880, 820, 110, C.mustard, 64, { sc: d, rot: -.012 });
  };
})();
