// h02: Fermat equation drawn on, stamp 'already proved', a second route arrow (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.h02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    K.txt(g, 'xⁿ + yⁿ = zⁿ', 540, 330, 130, C.ink, { a: P(0, .7, 'out3'), sc: .9 + .1 * P(0, .5, 'outBack') });
    K.line(g, 150, 370, 930, 370, 8, C.ink, P(.6, 1.3, 'out3'), 540, { amp: 2 });
    const s = P(1.3, 1.9, 'outBack'); if (s > .01) K.tag(g, 'already proved (Wiles)', 540, 520, 900, 110, C.mustard, 56, { sc: s, rot: -.04 });
    const a = P(2.4, 3.4, 'out3');
    K.stroke(g, [[170, 800], [170, 700], [540, 700], [910, 700], [910, 800]], 10, C.ink, a, 541, { amp: 2 });
    if (a > .9) K.stroke(g, [[870, 770], [910, 810], [950, 770]], 10, C.ink, 1, 543, { amp: 1 });
    const k = P(3.2, 3.9, 'outBack'); if (k > .01) K.tag(g, 'a second route', 540, 940, 640, 100, C.sky, 56, { sc: k, rot: .015 });
    K.txt(g, 'for large n', 540, 790, 60, C.ink, { a: P(3.4, 4, 'out3') });
  };
})();
