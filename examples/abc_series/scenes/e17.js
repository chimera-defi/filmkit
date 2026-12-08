// e17: K = 2^2^2^(12n+90): a tower of three 2s, too big for any computer (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e17 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const lv = [['2', 330, 520, 220, .1], ['2', 470, 400, 150, .7], ['2', 560, 320, 100, 1.3], ['12n+90', 650, 255, 60, 1.9]];
    K.txt(g, 'K =', 180, 520, 120, C.ink, { f: M, a: P(0, .4, 'out3') });
    lv.forEach(([s, x, y, px, a], i) => { const p = P(a, a + .5, 'outBack'); if (p > .01) K.txt(g, s, x, y, px, [C.orange, C.cobalt, C.green, C.ink][i], { f: M, al: 'left', sc: p }); });
    K.txt(g, 'a tower of three 2s', 540, 150, 64, C.grey, { a: P(2.3, 2.8, 'out3') });
    const m = P(2.7, 3.3, 'outBack'); if (m > .01) { g.save(); g.translate(540, 700); g.scale(m, m); K.rect(g, 0, 0, 300, 190, 9, C.ink, 1, 160); K.line(g, -60, 120, 60, 120, 9, C.ink, 1, 161); K.line(g, 0, 95, 0, 120, 9, C.ink, 1, 162); g.restore(); K.cross(g, 540, 700, 130, 14, C.coral, P(3.3, 3.9, 'out3'), 163); }
    const tg = P(3.8, 4.4, 'outBack'); if (tg > .01) K.tag(g, 'no computer could use it', 540, 925, 900, 100, C.mustard, 54, { sc: tg, rot: .012 });
  };
})();
