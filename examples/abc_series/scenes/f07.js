// f07: claimed ceiling band slightly above rad bar.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, B = 880, bob = Math.sin(t * 2.5) * 3 * P(2.4, 3, 'out3');
    K.line(g, 100, B, 980, B, 8, C.ink, P(0, .5, 'out3'), 370, { amp: 2 });
    const h = 380 * P(.2, 1, 'outBack'); g.fillStyle = C.sky; g.fillRect(180 + 9, B - h + 7, 260, h); K.rect(g, 310, B - h / 2, 260, h, 7, C.ink, 1, 371, { amp: 1.5 }); K.txt(g, 'rad', 310, B + 70, 64, C.ink);
    const bp = P(1.2, 2, 'out3'); if (bp > .01) { const top = B - 380 - 90; g.save(); g.globalAlpha = .85 * Math.min(1, bp * 2); g.fillStyle = C.mustard; g.fillRect(150 + 9, top + 7, 760 * bp, 90); g.restore(); K.rect(g, 530, top + 45, 760, 90, 7, C.ink, bp, 372, { amp: 1.5, dash: [18, 12] }); K.txt(g, 'rad^(1+tiny)', 340, top + 62, 50, C.dark, { a: bp }); }
    const m = P(2.2, 2.7, 'outBack'); if (m > .01) { K.blob(g, 740, B - 380 - 45 + bob, 30 * m, C.coral, { lw: 7, id: 373 }); K.txt(g, 'c', 740, B + 70, 64, C.ink); }
    const k = P(3, 3.5, 'outBack'); if (k > .01) K.tag(g, 'CLAIMED', 540, 190, 560, 120, C.orange, 80, { sc: k, rot: -.02, id: 374 });
  };
})();
