// z08: a phone with a spinner: does the loop ever stop? Spinner stops and a check appears (5 s). In principle only.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z08 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, p = P(0, .5, 'outBack'), stop = P(2.5, 2.9, 'out3');
    g.save(); g.translate(700, 500); g.scale(.88 + .12 * p, .88 + .12 * p);
    K.note(g, 0, 0, 380, 640, C.white, { lw: 9, id: 190, r: 40 });
    K.rect(g, 0, -10, 310, 480, 5, C.grey, 1, 191, { a: .6 });
    const a0 = (1 - stop) * t * 7;
    g.strokeStyle = C.ink; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.arc(0, -20, 90, a0, a0 + 4.6); g.stroke();
    if (stop > .01) { g.save(); g.globalAlpha *= stop; K.blob(g, 0, -20, 100, C.green, { lw: 8, id: 192 }); K.check(g, 0, -14, 50, 16, C.white, stop, 193); g.restore(); }
    K.txt(g, stop > .5 ? '0?' : 'next…', 0, 150, 52, C.ink);
    g.restore();
    K.txt(g, 'does this', 70, 230, 52, C.ink, { al: 'left', a: P(.4, .9, 'out3'), rot: -.05 }); K.txt(g, 'ever hit 0?', 70, 296, 52, C.ink, { al: 'left', a: P(.6, 1.1, 'out3'), rot: -.05 });
    const k = P(3.2, 3.8, 'outBack'); if (k > .01) K.tag(g, 'WOULD answer it, in principle', 540, 900, 880, 84, C.violet, 46, { sc: k, rot: -.01 });
    K.txt(g, 'a test case for loop-checking software', 540, 985, 40, C.grey, { a: P(4, 4.5, 'out3') });
  };
})();
