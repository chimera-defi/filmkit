// e06: A sum to test: 2 + 9 = 11 with a, b, c above and note '2 and 9 share no prime' below (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const tiles = [
      ['2', 'a', 190, C.orange, -.2, .35, 61],
      ['9', 'b', 540, C.green, .85, 1.35, 62],
      ['11', 'c', 890, C.sky, 1.85, 2.35, 63]
    ];

    // Three big tiles in a row with a, b, c above, popping in left to right
    tiles.forEach(([num, lab, x, col, t0, t1, id], i) => {
      const pp = P(t0, t1, 'outBack');
      if (pp <= .01) return;
      const bob = Math.sin(t * 2.2 + i * 1.1) * 4;
      K.txt(g, lab, x, 275 + bob * .4, 64, C.ink, { f: M, a: Math.min(1, pp * 1.6) });
      g.save(); g.translate(x, 435 + bob); g.scale(pp, pp);
      K.note(g, 0, 0, 220, 220, col, { id });
      K.txt(g, num, 0, 54, 150, C.ink, { f: M });
      g.restore();
    });

    // '+' and '=' between tiles
    const pPlus = P(.45, .85, 'out3'), pEq = P(1.45, 1.85, 'out3');
    if (pPlus > .01) K.txt(g, '+', 365, 480, 130, C.ink, { f: M, a: pPlus, sc: .8 + .2 * pPlus });
    if (pEq > .01) K.txt(g, '=', 715, 480, 130, C.ink, { f: M, a: pEq, sc: .8 + .2 * pEq });

    // Note below and pen arrow pointing up between the first two tiles
    const np = P(2.7, 3.25, 'outBack');
    if (np > .01) {
      K.tag(g, '2 and 9 share no prime', 540, 845 + Math.sin(t * 2.0 + 3) * 3.5, 840, 116, C.mustard, 60, { sc: np, rot: -.012, id: 64 });
    }
    K.arrow(g, 365, 768, 365, 545, 10, C.ink, P(3.15, 3.7, 'out3'), 65);
  };
})();
