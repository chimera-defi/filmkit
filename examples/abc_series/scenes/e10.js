// e10: Another sum: 1 + 8 = 9 (5 s). Three big tiles with a, b, c above; arrows down to prime products and 'no primes' under 1.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e10 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const tiles = [
      { l: 'a', n: '1', x: 190, col: C.grey, a: 0, b: .35, id: 10 },
      { l: 'b', n: '8', x: 540, col: C.orange, a: .40, b: .80, id: 11 },
      { l: 'c', n: '9', x: 890, col: C.green, a: .85, b: 1.25, id: 12 },
    ];
    tiles.forEach((d, i) => {
      const sc = i === 0 ? (.90 + .10 * P(d.a, d.b, 'outBack')) : P(d.a, d.b, 'outBack');
      if (sc <= .01) return;
      const bob = Math.sin(t * 2.1 + i * 1.4) * 3.5;
      const la = i === 0 ? (.85 + .15 * P(0, .25, 'out3')) : P(d.a, d.a + .3, 'out3');
      K.txt(g, d.l, d.x, 222, 64, C.ink, { f: M, a: la });
      g.save(); g.translate(d.x, 375 + bob); g.rotate((i - 1) * .016); g.scale(sc, sc);
      K.note(g, 0, 0, 200, 200, d.col, { lw: 8, id: d.id });
      K.txt(g, d.n, 0, 48, 136, C.ink, { f: M });
      g.restore();
    });

    const pPlus = P(.22, .50, 'outBack'), pEq = P(.68, .96, 'outBack');
    if (pPlus > .01) K.txt(g, '+', 365, 412, 108, C.ink, { f: M, sc: pPlus });
    if (pEq > .01) K.txt(g, '=', 715, 412, 108, C.ink, { f: M, sc: pEq });

    const np = P(1.50, 1.95, 'outBack');
    if (np > .01) {
      const nbob = Math.sin(t * 2.2 + .5) * 3;
      g.save(); g.translate(184, 745 + nbob); g.rotate(-.03); g.scale(np, np);
      K.note(g, 0, 0, 268, 152, C.white, { lw: 6, off: 7, id: 31 });
      K.txt(g, 'no', 0, -14, 56, C.ink);
      K.txt(g, 'primes', 0, 48, 56, C.ink);
      g.restore();
    }

    const a8 = P(2.05, 2.50, 'inOut3');
    if (a8 > .01) K.arrow(g, 540, 500, 540, 660, 9, C.ink, a8, 41);
    const p8 = P(2.45, 2.85, 'out3');
    if (p8 > .01) {
      g.save(); g.globalAlpha = p8; K.note(g, 550, 745, 410, 124, C.mustard, { lw: 6, off: 7, id: 32 }); g.restore();
      K.txt(g, '2 × 2 × 2', 550, 770, 70, C.ink, { f: M, a: p8, sc: .92 + .08 * P(2.45, 2.90, 'outBack') });
    }

    const a9 = P(2.95, 3.40, 'inOut3');
    if (a9 > .01) K.arrow(g, 890, 500, 890, 660, 9, C.ink, a9, 51);
    const p9 = P(3.35, 3.75, 'out3');
    if (p9 > .01) {
      g.save(); g.globalAlpha = p9; K.note(g, 905, 745, 250, 124, C.mustard, { lw: 6, off: 7, id: 33 }); g.restore();
      K.txt(g, '3 × 3', 905, 770, 70, C.ink, { f: M, a: p9, sc: .92 + .08 * P(3.35, 3.80, 'outBack') });
    }
  };
})();
