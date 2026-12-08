// e12: this time c = 9 is longer than rad = 6; the extra 3 is marked (5 s). 1 unit = 90 px.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e12 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace', U = 90, X0 = 120;
    const bar = (y, lab, n, col, a, b, id) => { const w = n * U * P(a, b, 'inOut3'); K.txt(g, lab, X0, y - 50, 90, C.ink, { al: 'left', f: M, a: P(a - .2, a + .3, 'out3') });
      if (w > 4) { g.fillStyle = col; g.fillRect(X0 + 9, y + 7, w, 110); K.rect(g, X0 + w / 2, y + 60, w, 110, 8, C.ink, 1, id, { amp: 2 }); } };
    bar(330, 'c = 9', 9, C.coral, .3, 1.3, 41); bar(650, 'rad = 6', 6, C.sky, 1.7, 2.6, 42);
    const ex = P(3, 3.6, 'out3'); if (ex > .01) { K.arrow(g, X0 + 6 * U + 5, 560, X0 + 6 * U + 5, 440, 9, C.ink, ex, 43); K.txt(g, 'the extra 3', X0 + 6 * U + 30, 530, 58, C.coral, { al: 'left', a: ex }); }
    const tg = P(3.6, 4.2, 'outBack'); if (tg > .01) K.tag(g, 'c beats rad', 540, 905, 560, 110, C.mustard, 70, { sc: tg, rot: -.015 });
  };
})();
