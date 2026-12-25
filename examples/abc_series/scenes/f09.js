// f09: closing sticky, Claimed underlined; computer-checked, no peer review.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f09 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, p = P(0, .6, 'outBack'), bob = Math.sin(t * 2) * 4;
    g.save(); g.translate(540, 480 + bob); g.rotate(-.02); g.scale(p, p); K.note(g, 0, 0, 860, 500, C.mustard, { lw: 9, id: 391 });
    K.txt(g, 'Claimed,', 0, -70, 120, C.ink); K.txt(g, 'computer-checked,', 0, 70, 84, C.ink); K.txt(g, 'no peer review', 0, 190, 84, C.ink);
    g.font = '900 120px Inter, sans-serif'; const w = g.measureText('Claimed,').width; K.line(g, -w / 2, -30, w / 2 - 40, -26, 10, C.coral, P(1.3, 2.1, 'inOut3'), 392, { amp: 2 }); g.restore();
  };
})();
