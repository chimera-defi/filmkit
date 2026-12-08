// f08: exponent number line, rad^1 and our record 1.57.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f08 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, Y = 560, X1 = 150, XR = X1 + .57 * 700, bob = Math.sin(t * 2.2) * 4;
    K.txt(g, 'exponent of rad', 540, 220, 80, C.ink, { a: P(0, .4, 'out3') });
    K.arrow(g, 90, Y, 990, Y, 10, C.ink, P(.1, 1, 'out3'), 380, { amp: 2 });
    K.line(g, X1, Y - 40, X1, Y + 40, 10, C.ink, P(.9, 1.2, 'out3'), 381); K.txt(g, 'rad^1', X1 + 20, Y + 130, 72, C.ink, { a: P(1, 1.4, 'out3') });
    const r = P(1.6, 2.2, 'outBack'); if (r > .01) { K.blob(g, XR, Y, 36 * r, C.coral, { lw: 8, id: 382 }); K.txt(g, '1.57', XR, Y - 90, 80, C.ink, { a: Math.min(1, r * 2) }); }
    const k = P(2.8, 3.4, 'outBack'); if (k > .01) { g.save(); g.translate(XR + 40, 830 + bob); g.rotate(.03); g.scale(k, k); K.note(g, 0, 0, 340, 130, C.mustard, { lw: 7, id: 383 }); K.txt(g, 'ours', 0, 26, 76, C.ink); g.restore(); }
  };
})();
