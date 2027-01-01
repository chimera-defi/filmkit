// e15: the claim: c <= K x rad^(1 + 1/(n+1)); three parts colour-keyed (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e15 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace', x0 = 60, cw = 68, y = 240;
    const f = P(0, .5, 'outBack'); g.save(); g.translate(540, y); g.scale(.9 + .1 * f, .9 + .1 * f); g.translate(-540, -y); g.globalAlpha = Math.min(1, f * 3);
    K.txt(g, 'c', x0, y, 120, C.orange, { f: M, al: 'left' }); K.txt(g, '≤', x0 + cw * 2, y, 120, C.ink, { f: M, al: 'left' }); K.txt(g, 'K', x0 + cw * 4, y, 120, C.cobalt, { f: M, al: 'left' });
    K.txt(g, '·', x0 + cw * 5, y, 120, C.ink, { f: M, al: 'left' }); K.txt(g, 'rad', x0 + cw * 6, y, 120, C.ink, { f: M, al: 'left' }); K.txt(g, '1+1/(n+1)', x0 + cw * 9 + 6, y - 84, 68, C.green, { f: M, al: 'left' }); g.restore();
    const rows = [['c', 'the sum\'s top number', C.orange, 1.1, [x0, x0 + 68]], ['K', 'a huge number set by n', C.cobalt, 2.1, [x0 + cw * 4, x0 + cw * 5 - 6]], ['1+', 'a power just above 1', C.green, 3.1, [x0 + cw * 9 + 6, x0 + cw * 9 + 6 + 372]]];
    rows.forEach(([k, lab, col, a, [u0, u1]], i) => { const p = P(a, a + .5, 'out3'); if (p > 0) K.line(g, u0, y + (i == 2 ? -56 : 24), u0 + (u1 - u0) * p, y + (i == 2 ? -54 : 26), 12, col, 1, 120 + i, { amp: 2 });
      const yy = 470 + i * 150; if (p > .01) { g.save(); g.globalAlpha = p; K.blob(g, 130, yy, 32, col, { id: 130 + i }); K.txt(g, lab, 200, yy + 20, 66, C.ink, { al: 'left' }); g.restore(); } });
    const tg = P(3.7, 4.3, 'outBack'); if (tg > .01) K.tag(g, 'CLAIMED, computer-checked', 540, 890, 800, 100, C.coral, 50, { sc: tg, rot: .015 });
  };
})();
