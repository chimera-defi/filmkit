// w08: the claim. CLAIMED stamp; the 128 bar pushes up into a dashed ceiling band and is held back.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w08 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, B = 930;
    const cp = P(0, .4, 'outBack'); g.save(); g.translate(190, 85); g.scale(.9 + .1 * cp, .9 + .1 * cp); g.globalAlpha *= Math.min(1, cp * 2); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id: 900 + 1 }); K.txt(g, '3 + 125 = 128', 0, 16, 44, C.ink); g.restore();
    K.line(g, 100, B, 980, B, 8, C.ink, P(0, .4, 'out3'), 910, { amp: 2 });
    const bar = (x, h, col, id, lab) => { g.fillStyle = col; g.fillRect(x - 130 + 9, B - h + 7, 260, h); K.rect(g, x, B - h / 2, 260, h, 7, C.ink, 1, id, { amp: 1.5 }); K.txt(g, lab, x, B + 62, 56, C.ink); };
    bar(300, 60, C.sky, 911, '30'); bar(740, 128 * 2.3, C.coral, 912, '128');
    const band = P(.3, .9, 'out3'); if (band > .01) { g.save(); g.globalAlpha *= .5; g.fillStyle = C.mustard; g.fillRect(100, 392, 880 * band, 70); g.restore(); K.line(g, 100, 392, 980, 392, 7, C.ink, band, 913, { amp: 2, dash: [26, 16] }); K.line(g, 100, 462, 980, 462, 7, C.ink, band, 914, { amp: 2, dash: [26, 16] }); }
    const push = P(1, 1.4, 'out3'), back = P(1.4, 1.8, 'outBack'), dy = 70 * push - 70 * back + (t > 1.8 ? Math.sin(t * 3) * 3 : 0);
    if (push > .01) { K.arrow(g, 740, 560 - dy, 740, 500 - dy, 12, C.orange, 1, 915, { amp: 1 }); const x = P(1.4, 1.9, 'out3'); if (x > .01) K.cross(g, 740, 362, 46, 12, C.orange, x, 916); }
    const s = P(1.9, 2.4, 'outBack'); if (s > .01) K.tag(g, 'CLAIMED', 540, 240, 520, 120, C.orange, 80, { sc: s, rot: -.07 });
  };
})();
