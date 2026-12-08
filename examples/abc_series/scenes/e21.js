// e21: status: CLAIMED stamp over the claim; proofs promised; not checked (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e21 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const n = P(0, .5, 'outBack'); g.save(); g.translate(540, 250); g.scale(.9 + .1 * n, .9 + .1 * n); g.globalAlpha = Math.min(1, n * 3); K.note(g, 0, 0, 900, 220, C.white, { id: 230 }); K.txt(g, 'c ≤ K · rad', -50, 40, 100, C.ink, { f: M }); K.txt(g, '1+1/(n+1)', 285, -38, 56, C.green, { f: M }); g.restore();
    const s = P(.9, 1.5, 'outBack'); if (s > .01) { g.save(); g.translate(560, 460); g.rotate(-.07); g.scale(1.3 - .3 * s, 1.3 - .3 * s); g.globalAlpha = s; K.rect(g, 0, 0, 520, 150, 12, C.coral, 1, 231, { amp: 2 }); K.txt(g, 'CLAIMED', 0, 38, 110, C.coral, {}); g.restore(); }
    [['Proofs', 'promised', 2], ['Checked', 'not yet', 3]].forEach(([a, b, k], i) => { const p = P(k * .8 - .2, k * .8 + .4, 'out3'); if (p > .01) { const y = 680 + i * 140; K.txt(g, a, 90, y, 74, C.ink, { al: 'left', a: p }); K.txt(g, b, 990, y, 74, i ? C.coral : C.orange, { al: 'right', a: p }); K.line(g, 90, y + 40, 990, y + 42, 6, C.grey, p, 240 + i, { amp: 2 }); } });
    K.txt(g, 'as of Dec 8, 2:05 a.m. Pacific', 540, 960, 56, C.grey, { a: P(3.6, 4.1, 'out3') });
  };
})();
