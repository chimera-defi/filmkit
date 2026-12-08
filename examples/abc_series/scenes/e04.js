// e04: 9 branches to two green 3 tiles; 9 = 3 × 3; mustard 'prime' tag under each 3 (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const bob = i => Math.sin(t * 2.1 + i * 1.2) * 3.5;

    const tile = (s, x, y, w, h, fill, px, sc, id, rot = 0) => {
      if (sc <= .01) return;
      g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc);
      K.note(g, 0, 0, w, h, fill, { lw: 7, id });
      K.txt(g, s, 0, px * .36, px, C.ink, { f: M });
      g.restore();
    };

    // Two pen branches from 9 down to the two 3 tiles
    const br = P(.25, .85, 'inOut3');
    K.line(g, 495, 260, 345, 392, 11, C.ink, br, 41, { amp: 2.5 });
    K.line(g, 585, 260, 735, 392, 11, C.ink, br, 42, { amp: 2.5 });

    // Top '9' note visible at t=0
    const s9 = .86 + .14 * P(0, .45, 'outBack');
    tile('9', 540, 175 + bob(0), 210, 180, C.white, 150, s9, 43, -.016);

    // Two green '3' tiles
    tile('3', 320, 475 + bob(1), 190, 175, C.green, 130, P(.8, 1.25, 'outBack'), 44, -.022);
    tile('3', 760, 475 + bob(2), 190, 175, C.green, 130, P(.92, 1.37, 'outBack'), 45, .022);

    // Equation '9 = 3 × 3'
    const eq = P(1.95, 2.55, 'out3'), eqSc = .92 + .08 * P(1.95, 2.6, 'outBack');
    if (eq > .01) {
      K.hl(g, 540, 858, 700, 128, C.mustard, eq, .6);
      K.txt(g, '9 = 3 × 3', 540, 896, 110, C.ink, { f: M, a: eq, sc: eqSc });
    }
    K.line(g, 200, 938, 880, 941, 9, C.green, P(2.45, 3.05, 'out3'), 46, { amp: 3 });

    // Mustard 'prime' tag under each 3 at the end
    const tg1 = P(3.15, 3.65, 'outBack'), tg2 = P(3.3, 3.8, 'outBack');
    if (tg1 > .01) K.tag(g, 'prime', 320, 642 + bob(3), 230, 88, C.mustard, 60, { rot: -.025, sc: tg1, id: 47 });
    if (tg2 > .01) K.tag(g, 'prime', 760, 642 + bob(4), 230, 88, C.mustard, 60, { rot: .025, sc: tg2, id: 48 });
  };
})();
