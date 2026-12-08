// t03: Five famous problems stacked as notes, pen circle round the whole stack, ALL CLAIMED tag.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const items = [
      { lines: ['Mordell (effective)'], x: 528, y: 170, w: 640, h: 100, rot: -0.026, fill: C.mustard, t0: 0.00 },
      { lines: ['Roth (effective)'],    x: 556, y: 288, w: 580, h: 100, rot:  0.025, fill: C.sky,     t0: 0.28 },
      { lines: ['Vojta'],               x: 518, y: 404, w: 330, h: 98,  rot: -0.032, fill: C.white,   t0: 0.56 },
      { lines: ['Skolem'],              x: 558, y: 520, w: 380, h: 98,  rot:  0.028, fill: C.mustard, t0: 0.84 },
      { lines: ['Riemann hypothesis,', 'every number field'],
                                        x: 536, y: 662, w: 700, h: 156, rot: -0.018, fill: C.sky,     t0: 1.12 },
    ];

    // Five staggered notes
    items.forEach((it, i) => {
      const p = P(it.t0, it.t0 + 0.42, 'outBack');
      const sc = i === 0 ? (0.78 + 0.22 * p) : p;
      if (sc <= 0.01) return;
      const dy = Math.sin(t * 2.1 + i * 1.1) * 3.5;
      g.save();
      g.translate(it.x, it.y + dy);
      g.rotate(it.rot);
      g.scale(sc, sc);
      K.note(g, 0, 0, it.w, it.h, it.fill, { lw: 7, off: 9, id: 50 + i * 7 });
      if (it.lines.length === 1) {
        K.txt(g, it.lines[0], 0, 20, 56, C.ink);
      } else {
        K.txt(g, it.lines[0], 0, -14, 56, C.ink);
        K.txt(g, it.lines[1], 0, 50, 56, C.ink);
      }
      g.restore();
    });

    // Hand-drawn pen loop around the entire stack (encloses all 5 notes cleanly)
    const cp = P(1.50, 2.35, 'inOut3');
    if (cp > 0) {
      const pts = [], cx = 540, cy = 438, rx = 478, ry = 378, a0 = -2.35;
      for (let k = 0; k <= 40; k++) {
        const a = a0 + (k / 38) * K.TAU;
        const ca = Math.cos(a), sa = Math.sin(a);
        const rr = 1 + 0.022 * Math.sin(a * 2 + 91);
        const x = cx + Math.sign(ca) * Math.pow(Math.abs(ca), 0.78) * rx * rr;
        const y = cy + Math.sign(sa) * Math.pow(Math.abs(sa), 0.78) * ry * rr;
        pts.push([x, y]);
      }
      K.stroke(g, pts, 13, C.orange, cp, 91, { amp: 4.5 });
    }

    // Coral tag: ALL CLAIMED
    const tp = P(2.05, 2.52, 'outBack');
    if (tp > 0.01) {
      K.tag(g, 'ALL CLAIMED', 540, 898 + Math.sin(t * 2.2) * 3, 470, 96, C.coral, 58, {
        rot: -0.025, sc: tp, lw: 7, off: 8, id: 97,
      });
    }
  };
})();
