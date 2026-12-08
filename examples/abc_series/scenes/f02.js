// f02: 5 + 8 = 13, rad = 130 bar tall, c bar short, check.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, B = 890, S = 3.2;
    K.txt(g, '5 + 8 = 13', 540, 150, 100, C.ink, { a: P(0, .4, 'out3') });
    K.txt(g, 'rad = 2·5·13 = 130', 540, 255, 72, C.ink, { a: P(.3, .8, 'out3') });
    const bar = (x, h, col, p, id, lab, val) => { const hh = h * p; if (p <= .01) return; g.fillStyle = col; g.fillRect(x - 130 + 9, B - hh + 7, 260, hh); K.rect(g, x, B - hh / 2, 260, hh, 7, C.ink, 1, id, { amp: 1.5 });
      K.txt(g, lab, x, B + 70, 64, C.ink); K.txt(g, val, x, B - hh - 24, 64, C.ink, { a: Math.min(1, p * 2) }); };
    K.line(g, 100, B, 980, B, 8, C.ink, P(0, .6, 'out3'), 310, { amp: 2 });
    bar(300, 130 * S, C.sky, P(.5, 1.5, 'outBack'), 311, 'rad', '130'); bar(740, 13 * S, C.coral, P(1.3, 1.8, 'outBack'), 312, 'c', '13');
    K.check(g, 800, 330, 70, 18, C.green, P(2.2, 2.8, 'out3'), 313);
  };
})();
