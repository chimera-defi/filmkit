// w12: Fermat, already proved (Wiles), a second route.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w12 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    K.txt(g, 'xⁿ + yⁿ = zⁿ', 540, 270, 130, C.ink, { a: P(0, .5, 'out3'), sc: .9 + .1 * P(0, .4, 'outBack') });
    K.line(g, 150, 310, 930, 310, 8, C.ink, P(.3, .8, 'out3'), 990, { amp: 2 });
    const s = P(.7, 1.2, 'outBack'); if (s > .01) K.tag(g, 'proved (Wiles)', 540, 450, 780, 110, C.mustard, 62, { sc: s, rot: -.04, id: 991 });
    const a = P(1.3, 2.1, 'out3');
    K.stroke(g, [[170, 760], [170, 650], [910, 650], [910, 760]], 11, C.ink, a, 992, { amp: 2 });
    if (a > .9) K.stroke(g, [[870, 720], [910, 765], [950, 720]], 11, C.ink, 1, 993, { amp: 1 });
    const k = P(2, 2.6, 'outBack'); if (k > .01) K.tag(g, 'a second route', 540, 900, 700, 110, C.sky, 62, { sc: k, rot: .015, id: 994 });
  };
})();
