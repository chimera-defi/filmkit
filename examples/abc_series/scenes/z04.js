// z04: ingredients. 1 + 8 = 9 as cards with coloured dots (primes as a number's ingredients): orange dots go in, green dots come out (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, Y = 340;
    const card = (x, dots, col, n, s, id) => { const p = P(s, s + .5, 'outBack'); if (p <= .01) return; g.save(); g.translate(x, Y); g.scale(p, p);
      K.note(g, 0, 0, 250, 310, C.white, { lw: 7, id }); dots.forEach(([dx, dy], i) => K.blob(g, dx, dy, 34, col, { lw: 5, id: id + 10 + i, a: P(s + .5 + i * .25, s + .8 + i * .25, 'outBack') }));
      K.txt(g, n, 0, 250, 110, C.ink, { a: P(s + 1.6, s + 2.1, 'out3') }); g.restore(); };
    card(190, [], C.orange, '1', .1, 120);
    card(540, [[-62, -40], [62, -40], [0, 56]], C.orange, '8', .4, 130);
    card(890, [[-45, -10], [45, -10]], C.green, '9', .9, 140);
    K.txt(g, '+', 365, Y + 28, 100, C.ink, { a: P(2.1, 2.5, 'out3') }); K.txt(g, '=', 715, Y + 28, 100, C.ink, { a: P(2.3, 2.7, 'out3') });
    const m = P(2.8, 3.4, 'outBack'); if (m > .01) { K.txt(g, 'orange in,', 540, 690, 66, C.orange, { sc: m }); K.txt(g, 'green out', 540, 770, 66, C.green, { sc: m }); }
    K.txt(g, '(a number’s ingredients = its primes)', 540, 850, 40, C.grey, { a: P(3.4, 3.9, 'out3') });
    const k = P(3.9, 4.4, 'outBack'); if (k > .01) K.tag(g, 'CLAIMED: few kinds of dot, rarely a big sum', 540, 940, 960, 66, C.mustard, 36, { sc: k });
  };
})();
