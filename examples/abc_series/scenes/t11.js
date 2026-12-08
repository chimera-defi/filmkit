// t11: Next: abc, drawn simply (3 s). Three stacked question notes with pen arrow chain, ending with a coral 'Part 2' tag and underline.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t11 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const notes = [
      { s: 'What is a prime?',    x: 470, y: 175, w: 740, h: 148, fill: C.violet, px: 66, rot: -.024, t0: 0,    t1: .45, id: 11 },
      { s: 'What is abc?',        x: 560, y: 430, w: 660, h: 148, fill: C.orange, px: 68, rot:  .022, t0: .62,  t1: 1.07, id: 12 },
      { s: 'What would it open?', x: 495, y: 685, w: 820, h: 148, fill: C.green,  px: 64, rot: -.018, t0: 1.24, t1: 1.69, id: 13 },
    ];
    notes.forEach((n, i) => {
      const p = P(n.t0, n.t1, 'outBack');
      if (i > 0 && p <= .01) return;
      const sc = i === 0 ? (.86 + .14 * p) : p;
      const a = i === 0 ? (.75 + .25 * P(0, .2, 'out3')) : Math.min(1, p * 3);
      const bob = Math.sin(t * 2.1 + i * 1.4) * 4;
      K.tag(g, n.s, n.x, n.y + bob, n.w, n.h, n.fill, n.px, { rot: n.rot, sc, a, lw: 8, id: n.id });
    });
    // Pen arrow chain connecting the three question notes
    K.arrow(g, 430, 260, 478, 344, 10, C.ink, P(.38, .72, 'inOut3'), 21);
    K.arrow(g, 555, 515, 510, 599, 10, C.ink, P(1.0, 1.34, 'inOut3'), 22);
    K.arrow(g, 650, 770, 712, 822, 10, C.ink, P(1.62, 1.92, 'inOut3'), 23);
    // Coral 'Part 2' tag on the right + pen underline
    const tp = P(1.75, 2.2, 'outBack');
    if (tp > .01) {
      const tbob = Math.sin(t * 2.3 + 4) * 3.5;
      K.tag(g, 'Part 2', 785, 892 + tbob, 330, 114, C.coral, 68, { rot: .032, sc: tp, a: Math.min(1, tp * 3), lw: 8, id: 14 });
    }
    K.line(g, 615, 972, 955, 982, 10, C.ink, P(2.15, 2.8, 'out3'), 24, { amp: 3.5 });
  };
})();
