// e09: c = 11 is a short bar, rad = 66 a long one, same scale (5 s). 1 unit = 12.7 px.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e09 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace', U = 12.6, X0 = 120;
    const row = (y, n, lab, col, a, b, id) => { const w = n * U * P(a, b, 'inOut3'); K.txt(g, lab, X0, y - 50, 90, C.ink, { al: 'left', f: M, a: P(a - .2, a + .3, 'out3') });
      if (w > 4) { g.save(); g.fillStyle = col; g.fillRect(X0 + 9, y + 7, w, 110); g.restore(); K.rect(g, X0 + w / 2, y + 60, w, 110, 8, C.ink, 1, id, { amp: 2 }); } };
    row(330, 11, 'c = 11', C.coral, .4, 1.4, 31); row(650, 66, 'rad = 66', C.sky, 1.8, 3, 32);
    const tg = P(3.5, 4.1, 'outBack'); if (tg > .01) K.tag(g, 'c is far below rad', 540, 905, 800, 110, C.mustard, 66, { sc: tg, rot: .015 });
  };
})();
