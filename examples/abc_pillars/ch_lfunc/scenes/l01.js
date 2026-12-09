// l01.js: Frame 0 Hero — The 3-rung Zeta Ladder: ζ(s) (Nov) -> L(s, χ) (Nov) -> ζ_F(s) (Dec ERH).
// Complete and punchy at t = 0 so Frame 0 is never blank.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l01 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3;
    K.dust(g, t, 50);

    // Side vertical ladder rails
    K.line(g, 145, 165, 145, 920, 12, C.grey, 1);
    K.line(g, 935, 165, 935, 920, 12, C.grey, 1);

    const rungs = [
      { y: 785, col: C.cobalt,  sym: 'ζ(s)',       sub: 'Rationals ℚ  ·  Nov RH',       badge: 'NOV',  bc: C.sky,     rot: -0.01 },
      { y: 530, col: C.green,   sym: 'L(s, χ)',    sub: 'Dirichlet chars  ·  Nov GRH',  badge: 'NOV',  bc: C.mustard, rot: 0.01 },
      { y: 265, col: C.violet,  sym: 'ζ_F(s)',     sub: 'EVERY number field F  ·  ERH', badge: 'DEC',  bc: C.orange,  rot: -0.012 },
    ];

    rungs.forEach((r, i) => {
      const bob = Math.sin(t * 2.3 + i * 1.1) * 4;
      const sc = i === 2 ? (1 + 0.018 * Math.sin(t * 3.4)) : (0.97 + 0.03 * e3(cl(t / 0.45)));
      K.note(g, 540, r.y + bob, 720, 185, r.col, { sc, border: i === 2 ? 14 : 11, rot: r.rot });
      const tc = K.ink(r.col);
      K.txt(g, r.sym, 345, r.y + 24 + bob, 82, tc, { sc });
      K.txt(g, r.sub, 540, r.y + 72 + bob, 32, tc, { sc, a: 0.92 });
      K.tag(g, r.badge, 775, r.y - 24 + bob, 160, 62, r.bc, 36, { sc, border: 6, r: 12 });
    });

    // Upward arrows between rungs
    K.arrow(g, 540, 680, 540, 635, 9, C.mustard, 1, 1);
    K.arrow(g, 540, 425, 540, 375, 9, C.orange, 1, 2);
  };
})();
