// e03: factor tree for 12 (12 -> 4, 3; 4 -> 2, 2); leaf primes pulse; 12 = 2 × 2 × 3 (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const bob = i => Math.sin(t * 2.1 + i * 1.1) * 3.5;

    const tile = (s, x, y, w, h, fill, px, sc, id, rot = 0) => {
      if (sc <= .01) return;
      g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc);
      K.note(g, 0, 0, w, h, fill, { lw: 7, id });
      K.txt(g, s, 0, px * .36, px, C.ink, { f: M });
      g.restore();
    };

    // Branches first so notes sit cleanly on top of endpoints
    const b1 = P(.35, .85, 'inOut3'), b2 = P(1.7, 2.2, 'inOut3');
    K.line(g, 565, 228, 415, 342, 10, C.ink, b1, 11, { amp: 2.5 });
    K.line(g, 635, 228, 785, 342, 10, C.ink, b1, 12, { amp: 2.5 });
    K.line(g, 365, 488, 265, 602, 10, C.ink, b2, 13, { amp: 2.5 });
    K.line(g, 435, 488, 535, 602, 10, C.ink, b2, 14, { amp: 2.5 });

    // Top '12' note visible at t=0
    const s12 = .86 + .14 * P(0, .45, 'outBack');
    tile('12', 600, 155 + bob(0), 210, 150, C.white, 120, s12, 21, -.018);

    // Leaf pulse starts at t=3.0
    const pls = i => {
      const a = P(3.0, 3.18, 'out3');
      if (a <= .001) return 1;
      const beat = Math.sin(P(3.0, 3.65, 'inOut3') * Math.PI) * .11;
      const hum = Math.sin((t - 3.0) * 4.5 + i * .9) * .03 * a;
      return 1 + beat + hum;
    };

    // Row 2: '4' (white) and '3' (green prime leaf)
    tile('4', 400, 415 + bob(1), 165, 150, C.white, 110, P(.7, 1.12, 'outBack'), 22, .016);
    tile('3', 800, 415 + bob(2), 165, 150, C.green, 110, P(.8, 1.22, 'outBack') * pls(2), 23, -.02);

    // Row 3: two '2' (orange prime leaves)
    tile('2', 250, 675 + bob(3), 165, 150, C.orange, 110, P(2.05, 2.48, 'outBack') * pls(0), 24, -.022);
    tile('2', 550, 675 + bob(4), 165, 150, C.orange, 110, P(2.15, 2.58, 'outBack') * pls(1), 25, .02);

    // Equation under the tree
    const eq = P(3.15, 3.7, 'out3'), eqSc = .92 + .08 * P(3.15, 3.75, 'outBack');
    if (eq > .01) {
      K.hl(g, 540, 882, 930, 118, C.mustard, eq, .6);
      K.txt(g, '12 = 2 × 2 × 3', 540, 916, 100, C.ink, { f: M, a: eq, sc: eqSc });
    }
    K.line(g, 85, 956, 995, 959, 9, C.orange, P(3.65, 4.25, 'out3'), 31, { amp: 3 });
  };
})();
