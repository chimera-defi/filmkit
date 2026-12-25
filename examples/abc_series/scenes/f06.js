// f06: biggest ratio we found: 1 + 4374 = 4375, c tower vs rad sliver.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, B = 900, bob = Math.sin(t * 2) * 3;
    K.txt(g, '1 + 4374 = 4375', 540, 150, 104, C.ink, { a: P(0, .4, 'out3') });
    K.txt(g, 'rad = 2·3·5·7 = 210', 540, 245, 64, C.ink, { a: P(.3, .8, 'out3') });
    const bar = (x, h, col, p, id, lab, val) => { const hh = h * p; if (p <= .01) return; g.fillStyle = col; g.fillRect(x - 130 + 9, B - hh + 7, 260, hh); K.rect(g, x, B - hh / 2, 260, hh, 7, C.ink, 1, id, { amp: 1.5 });
      K.txt(g, lab, x, B + 62, 56, C.ink); K.txt(g, val, x, B - hh - 20, 56, C.ink, { a: Math.min(1, p * 2) }); };
    K.line(g, 100, B, 980, B, 8, C.ink, P(0, .6, 'out3'), 360, { amp: 2 });
    bar(300, 30, C.sky, P(.5, 1, 'outBack'), 361, 'rad', '210'); bar(740, 480, C.coral, P(1, 2.4, 'out3'), 362, 'c', '4375');
    const k = P(2.8, 3.3, 'outBack'); if (k > .01) K.tag(g, 'ours', 300, 640 + bob, 260, 90, C.mustard, 60, { sc: k, rot: -.03, id: 363 });
  };
})();
