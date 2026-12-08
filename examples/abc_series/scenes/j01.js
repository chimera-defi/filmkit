// j01: big card, bars rad 30 vs c 128, bracket, three puzzle dots joining one key.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.j01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const cp = P(0, .5, 'outBack'); g.save(); g.translate(540, 190); g.scale(cp, cp); K.note(g, 0, 0, 760, 170, C.mustard, { lw: 8, id: 701 }); K.txt(g, '3 + 125 = 128', 0, 32, 96, C.ink); g.restore();
    const b1 = P(.6, 1.3, 'out3'), b2 = P(1.2, 2, 'out3'), X0 = 200, U = 5;
    K.txt(g, 'rad', 110, 440, 60, C.ink, { a: b1 }); K.txt(g, '30', X0 + 30 * U + 30, 440, 60, C.ink, { a: b1, al: 'left' });
    if (b1 > .01) { g.fillStyle = C.sky; g.fillRect(X0 + 8, 395, 30 * U * b1, 70); K.rect(g, X0 + 15 * U, 430, 30 * U, 70, 7, C.ink, b1, 702); }
    K.txt(g, 'rad = 3 × 5 × 2: the primes', 540, 512, 40, C.ink, { a: b1 });
    K.txt(g, 'c', 110, 580, 60, C.ink, { a: b2 }); K.txt(g, '128', X0 + 128 * U + 20, 580, 56, C.ink, { a: b2, al: 'left' });
    if (b2 > .01) { g.fillStyle = C.coral; g.fillRect(X0 + 8, 535, 128 * U * b2, 70); K.rect(g, X0 + 64 * U, 570, 128 * U, 70, 7, C.ink, b2, 703); }
    const br = P(2.1, 2.8, 'out3'); K.tag(g, "abc: c can't go far past rad", 540, 700, 900, 90, C.orange, 44, { sc: P(2.1, 2.6, 'outBack'), id: 704 });
    const d = P(3, 4, 'inOut3');
    for (let i = 0; i < 3; i++) { const x = 220 + i * 40 + (540 - 220 - i * 40) * 0 , y = 790, tx = 540 + (i - 1) * 0; const q = P(2.9 + i * .15, 3.3 + i * .15, 'outBack');
      K.blob(g, 220 + i * 100, y, 38 * q, C.violet, { id: 710 + i }); K.txt(g, '?', 220 + i * 100, y + 20, 56, C.white, { a: q });
      K.arrow(g, 220 + i * 100, y + 50, 640, 870 + (i - 1) * 14, 6, C.ink, d, 720 + i * 10, { amp: 2 }); }
    const kp = P(3.4, 4, 'outBack'); g.save(); g.translate(780, 880); g.scale(kp, kp); K.blob(g, 0, 0, 52, C.mustard, { id: 730 }); K.blob(g, 0, 0, 18, C.paper, { id: 731 }); K.line(g, 52, 0, 140, 0, 20, C.ink, 1, 732, { amp: 1 }); K.line(g, 52, 0, 140, 0, 9, C.mustard, 1, 733, { amp: 0 }); g.restore();
    K.txt(g, 'would reach many puzzles', 540, 985, 50, C.ink, { a: P(4, 4.5, 'out3') });
  };
})();
