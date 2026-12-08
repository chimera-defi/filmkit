// g06: sticky note CLAIMED with a+b=c card (5 s)
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.g06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const k = P(0, .6, 'outBack'), bob = Math.sin(t * 2) * 4;
    if (k > .01) { g.save(); g.translate(540, 300 + bob); g.rotate(-.025); g.scale(k, k);
      K.note(g, 0, 0, 900, 300, C.green, { lw: 8, id: 540 });
      K.txt(g, 'CLAIMED:', 0, -40, 90, C.ink); K.txt(g, 'abc holds here too', 0, 70, 80, C.ink); g.restore(); }
    const L = [['a', 190, C.sky], ['b', 540, C.coral], ['c', 890, C.mustard]];
    L.forEach(([s, x, col], i) => { const q = P(1.2 + i * .35, 1.7 + i * .35, 'outBack'); if (q < .01) return;
      K.note(g, x, 700, 220 * q, 220 * q, col, { lw: 8, id: 550 + i }); K.txt(g, s, x, 770, 150, C.ink, { a: q }); });
    K.txt(g, '+', 365, 770, 120, C.ink, { a: P(1.6, 2, 'out3') }); K.txt(g, '=', 715, 770, 120, C.ink, { a: P(2.3, 2.7, 'out3') });
    K.txt(g, 'as stated in the Lean files', 540, 920, 56, C.ink, { a: P(3.2, 3.8, 'out3') });
  };
})();
