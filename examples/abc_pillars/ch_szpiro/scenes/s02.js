// s02.js: Frey's recipe — turn 1 + 8 = 9 into y^2 = x(x - 1)(x + 8) with roots -8, 0, +1.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s02 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    // Top sum card: 1 + 8 = 9
    K.tag(g, '1  +  8  =  9', 540, 145, 620, 118, C.orange, 68);
    K.txt(g, 'a = 1      b = 8      c = 9', 540, 255, 38, C.grey);

    // Arrow down to the Frey curve box
    const ap = e3(cl((t - 0.35) / 0.5));
    K.arrow(g, 540, 278, 540, 355, 8, C.mustard, ap);

    // Plot card
    K.note(g, 540, 620, 920, 470, C.panel, { bc: C.cobalt, border: 12 });
    const cx = 695, cy = 620, sx = 62, sy = 4.6;
    K.line(g, 110, cy, 970, cy, 3, 'rgba(244,241,234,.24)', 1);
    K.line(g, cx, 415, cx, 825, 3, 'rgba(244,241,234,.24)', 1);

    // Draw y^2 = x(x - 1)(x + 8) using scaled coordinates: roots -8, 0, +1
    const cp = e3(cl((t - 0.8) / 1.4));
    const clip = [95, 400, 890, 440];
    K.ecurve(g, cx, cy, sx, sy, -8, 0, 1, C.sky, 16, { clip, xmax: 4.5, p: cp, a: 0.25 });
    K.ecurve(g, cx, cy, sx, sy, -8, 0, 1, C.sky, 7, { clip, xmax: 4.5, p: cp });

    // Three roots pop in sequentially
    const roots = [
      { x: -8, lbl: '−8 (−b)', col: C.orange,  t0: 0.55, dy: 54, dx: 0 },
      { x: 0,  lbl: '0',       col: C.mustard, t0: 0.85, dy: -36, dx: 0 },
      { x: 1,  lbl: '+1 (+a)', col: C.green,   t0: 1.15, dy: 56, dx: 34 },
    ];
    roots.forEach(r => {
      const p = ob(cl((t - r.t0) / 0.35));
      if (p <= 0) return;
      const px = cx + r.x * sx;
      K.blob(g, px, cy, 13 * p, r.col);
      K.txt(g, r.lbl, px + r.dx, cy + r.dy, 30, C.ink, { a: p });
    });

    // Bottom equation
    const eqP = ob(cl((t - 1.9) / 0.35));
    if (eqP > 0) {
      K.tag(g, 'y² = x(x − 1)(x + 8)', 540, 930, 760, 96, C.paper, 52, { sc: 0.92 + 0.08 * eqP });
    }
  };
})();
