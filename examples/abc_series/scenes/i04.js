(() => { window.SCENES = window.SCENES || {};
  window.SCENES.i04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    [['posted', 270, C.sky, -.02, 0], ['famous', 810, C.mustard, .02, .25]].forEach(([s, x, c, r, d], i) => {
      const p = P(d, d + .5, 'outBack'); if (p < .01) return;
      g.save(); g.translate(x, 460 + bob * (i ? -1 : 1)); g.rotate(r); g.scale(p, p);
      K.note(g, 0, 0, 440, 520, c, { lw: 7, id: 660 + i });
      K.txt(g, s, 0, -150, s.length > 6 ? 62 : 80, C.ink);
      [-30, 40, 110].forEach((y, j) => K.line(g, -150, y, 150 - j * 40, y, 12, C.ink, P(d + .4 + j * .15, d + 1, 'out3'), 665 + i * 3 + j, { amp: 2 }));
      g.restore(); });
    const e = P(1, 1.6, 'outBack');
    if (e > .01) K.txt(g, '?', 540, 505 + bob * .5, 92, C.coral, { a: e });
    const m = P(2.3, 2.9, 'outBack'); if (m > .01) K.tag(g, 'match?', 540, 900, 400, 110, C.orange, 72, { sc: m, rot: -.02, id: 683 });
  };
})();
