// z07: a wobbly stool labelled "assumed" becomes a steady stool labelled "proved (if it holds)" (5 s). Would firm up shaky guarantees.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, s = P(2.4, 2.9, 'out3'), wob = (1 - s) * Math.sin(t * 6.5) * .07, sh = (1 - s) * Math.sin(t * 6.5) * 6;
    g.save(); g.translate(540, 560); g.rotate(wob);
    const lp = P(0, .8, 'out3');
    [[-170, 0, -200, 250], [170, 0, 200, 250], [0, 0, 0, 250]].forEach(([x0, y0, x1, y1], i) => K.line(g, x0, y0, x1, y1, 22, C.ink, lp, 180 + i, { amp: 2 }));
    K.note(g, 0, 0, 600, 80, s > .5 ? C.green : C.coral, { lw: 8, id: 183 });
    K.txt(g, s > .5 ? 'PROVED, IF IT HOLDS' : 'ASSUMED', 0, 20, 40, C.ink);
    g.restore();
    K.txt(g, 'guarantees that say', 540, 220, 58, C.ink, { a: P(.3, .8, 'out3') }); K.txt(g, '“if this big thing is true…”', 540, 296, 58, C.ink, { a: P(.5, 1, 'out3') });
    const w = P(2.9, 3.5, 'outBack'); if (w > .01) K.tag(g, 'WOULD firm up some, if it holds', 540, 940, 900, 80, C.orange, 44, { sc: w, rot: .01 });
  };
})();
