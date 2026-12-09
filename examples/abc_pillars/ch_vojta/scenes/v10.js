// v10.js: Ackermann-size bounds — why "effective" still means numbers far too huge to run.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v10 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.dust(g, t, 44);

    K.tag(g, 'THE CATCH: ACKERMANN BOUNDS', 540, 122, 840, 84, C.coral, 44, { border: 10 });

    // Bar chart comparing scales: Universe atoms -> Googol -> 10^10^10 -> Ackermann A(k, n) shooting off top
    const baseY = 785;
    K.line(g, 100, baseY, 980, baseY, 8, C.ink, 1);

    const bars = [
      { x: 200, h: 70,  col: C.sky,     lbl: '10⁸⁰',      sub: 'atoms',      t0: 0.2 },
      { x: 400, h: 155, col: C.green,   lbl: '10¹⁰⁰',     sub: 'googol',     t0: 0.6 },
      { x: 600, h: 270, col: C.mustard, lbl: '2^2^2^n',   sub: 'tower',      t0: 1.0 },
      { x: 825, h: 455, col: C.coral,   lbl: 'A(k, n)',   sub: 'Ackermann',  t0: 1.5 },
    ];

    bars.forEach((b, i) => {
      const p = e3(cl((t - b.t0) / 0.65));
      const bh = b.h * p;
      if (bh > 4) {
        const y = baseY - bh / 2;
        K.note(g, b.x, y, 155, bh, b.col, { border: 8, r: 14 });
        if (i === 3 && p > 0.85) {
          // Upward overflow arrow clear of top banner
          K.arrow(g, b.x + 108, baseY - bh + 50, b.x + 108, 220, 10, C.coral, cl((t - 2.1) / 0.35), 9);
        }
        K.txt(g, b.lbl, b.x, baseY - bh - 34, i === 3 ? 46 : 40, b.col);
      }
      K.txt(g, b.sub, b.x, baseY + 52, 34, C.ink);
    });

    const pBot = ob(cl((t - 2.4) / 0.38));
    if (pBot > 0.01) {
      K.tag(g, 'PROVABLE IN PRINCIPLE · UNRUNNABLE IN PRACTICE', 540, 935, 920, 88, C.steel, 33, { sc: pBot, bc: C.coral, border: 8, tc: C.paper });
    }
  };
})();
