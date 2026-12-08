// g07: a bar rising labelled height (5 s)
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.g07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const BY = 850, h = P(.6, 2.4, 'inOut3') * 600;
    K.line(g, 100, BY, 980, BY, 9, C.ink, P(0, .6, 'out3'), 560, { amp: 3 });
    K.note(g, 440, BY - h / 2 - 4, 240, Math.max(4, h), C.sky, { lw: 8, id: 561 });
    K.txt(g, 'a + bi', 440, BY + 90, 80, C.ink, { a: P(.2, .7, 'out3') });
    const q = P(2.4, 3, 'out3');
    if (q > .01) { K.arrow(g, 700, BY, 700, BY - 600 * q, 9, C.coral, q, 562, { amp: 2 }); K.txt(g, 'height', 830, 560, 88, C.ink, { a: q, rot: .03 }); }
    const f = P(3.4, 4, 'outBack'); if (f > .01) K.blob(g, 440, BY - 600 - 50 + Math.sin(t * 2) * 4, 34 * f, C.mustard, { lw: 6, id: 563 });
  };
})();
