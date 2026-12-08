// f03: 3 + 125 = 128, c bar taller than rad bar.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, B = 890, S = 4, bob = Math.sin(t * 3) * 4 * P(2.5, 3, 'out3');
    K.txt(g, '3 + 125 = 128', 540, 150, 100, C.ink, { a: P(0, .4, 'out3') });
    K.txt(g, 'rad = 2·3·5 = 30', 540, 250, 72, C.ink, { a: P(.3, .8, 'out3') });
    const bar = (x, h, col, p, id, lab, val) => { const hh = h * p; if (p <= .01) return; g.fillStyle = col; g.fillRect(x - 130 + 9, B - hh + 7, 260, hh); K.rect(g, x, B - hh / 2, 260, hh, 7, C.ink, 1, id, { amp: 1.5 });
      K.txt(g, lab, x, B + 70, 64, C.ink); K.txt(g, val, x, B - hh - 24, 64, C.ink, { a: Math.min(1, p * 2) }); };
    K.line(g, 100, B, 980, B, 8, C.ink, P(0, .6, 'out3'), 320, { amp: 2 });
    bar(300, 30 * S, C.sky, P(.5, 1.2, 'outBack'), 321, 'rad', '30'); bar(740, 128 * S, C.coral, P(1.2, 2.2, 'outBack'), 322, 'c', '128');
    const q = P(2.4, 2.9, 'outBack'); if (q > .01) { g.save(); g.translate(540, 520 + bob); g.rotate(.15); g.scale(q, q); K.txt(g, '!', 0, 60, 200, C.orange); g.restore(); }
  };
})();
