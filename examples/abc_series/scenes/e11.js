// e11: rad(1 x 8 x 9): 8 gives 2 (once), 9 gives 3 (once), 1 gives nothing; 2 x 3 = 6 (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e11 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const col = [['8', 190, C.orange], ['9', 540, C.green], ['1', 890, C.grey]];
    col.forEach(([s, x, f], i) => { const p = P(.1 + i * .2, .5 + i * .2, 'outBack'); if (p > .01) { g.save(); g.translate(x, 190); g.scale(p, p); K.note(g, 0, 0, 200, 170, f, { id: 60 + i }); K.txt(g, s, 0, 52, 130, K.ink(f), { f: M }); g.restore(); } });
    const a = P(1, 1.6, 'out3'); K.arrow(g, 190, 300, 190, 300 + 120 * a, 9, C.ink, a, 70); K.arrow(g, 540, 300, 540, 300 + 120 * P(1.2, 1.8, 'out3'), 9, C.ink, P(1.2, 1.8, 'out3'), 71);
    const n1 = P(1.7, 2.2, 'outBack'), n2 = P(1.9, 2.4, 'outBack'); if (n1 > .01) { g.save(); g.translate(190, 520); g.scale(n1, n1); K.note(g, 0, 0, 150, 150, C.orange, { id: 72 }); K.txt(g, '2', 0, 44, 110, C.ink, { f: M }); g.restore(); K.txt(g, 'just once', 190, 660, 56, C.grey, { a: n1 }); }
    if (n2 > .01) { g.save(); g.translate(540, 520); g.scale(n2, n2); K.note(g, 0, 0, 150, 150, C.green, { id: 73 }); K.txt(g, '3', 0, 44, 110, C.ink, { f: M }); g.restore(); K.txt(g, 'just once', 540, 660, 56, C.grey, { a: n2 }); }
    K.txt(g, 'no primes', 890, 400, 60, C.grey, { a: P(1.4, 1.9, 'out3') });
    const e = P(2.9, 3.5, 'out3'); if (e > .01) { K.hl(g, 340, 825, 400, 130, C.mustard, e, .55); K.txt(g, '2 × 3', 340, 870, 130, C.ink, { f: M, a: e }); }
    const r = P(3.7, 4.3, 'outBack'); if (r > .01) K.txt(g, '= 6', 590, 870, 130, C.orange, { f: M, sc: r, al: 'left' });
  };
})();
