// s05.js: Start with the simplest sum (12-15 s)
// Giant 2 + 9 = 11 (mono 240 px) as die-cut number tiles (2 orange/amber, 9 forest/teal, 11 cobalt),
// + and = as bold marks, labels "a", "b", "c" (72 px) above, bracket under 2 and 9 with "no shared prime" (60 px).
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';

  function drawTile(g, K, x, y, w, h, col, tc, text, px, sc, rot) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(x, y);
    g.rotate(rot);
    g.scale(sc, sc);
    K.card(g, 0, 0, w, h, col, { border: 14, r: 24 });
    K.txt(g, text, 0, px * 0.34, px, tc, { f: MONO, sh: false });
    g.restore();
  }

  window.SCENES.s05 = function (g, t, K) {
    const cy = 485;
    const b1 = Math.sin(t * 2.5) * 6;
    const b2 = Math.sin(t * 2.5 + 1.1) * 6;
    const b3 = Math.sin(t * 2.5 + 2.2) * 6;

    // Tile 2 (amber/orange) + label "a" — already on screen at t=0
    const p2 = FK.lerp(0.88, 1.0, FK.prog(t, 0.0, 0.42, 'outBack'));
    drawTile(g, K, 148, cy + b1, 168, 256, K.C.orange, K.C.ink, '2', 236, p2, -0.035 + Math.sin(t * 1.9) * 0.012);
    K.txt(g, 'a', 148, 272 + b1 * 0.6, 72, K.C.white, { f: MONO, sc: p2 });

    // '+' mark
    const pPlus = FK.prog(t, 0.22, 0.62, 'out3');
    if (pPlus > 0.01) {
      const px = 294, py = cy, r = 30 * pPlus;
      K.line(g, px - r, py, px + r, py, 18, K.C.white);
      K.line(g, px, py - r, px, py + r, 18, K.C.white);
    }

    // Tile 9 (forest/teal) + label "b"
    const p9 = FK.prog(t, 0.45, 0.95, 'outBack');
    drawTile(g, K, 440, cy + b2, 168, 256, K.C.forest, K.C.white, '9', 236, p9, 0.03 + Math.sin(t * 1.9 + 1) * 0.012);
    if (p9 > 0.05) {
      K.txt(g, 'b', 440, 272 + b2 * 0.6, 72, K.C.white, { f: MONO, sc: p9 });
    }

    // '=' mark
    const pEq = FK.prog(t, 0.88, 1.25, 'out3');
    if (pEq > 0.01) {
      const ex = 594, ey = cy, r = 30 * pEq;
      K.line(g, ex - r, ey - 22, ex + r, ey - 22, 18, K.C.white);
      K.line(g, ex - r, ey + 22, ex + r, ey + 22, 18, K.C.white);
    }

    // Tile 11 (cobalt) + label "c"
    const p11 = FK.prog(t, 1.12, 1.65, 'outBack');
    drawTile(g, K, 834, cy + b3, 312, 256, K.C.cobalt, K.C.white, '11', 236, p11, -0.02 + Math.sin(t * 1.9 + 2) * 0.012);
    if (p11 > 0.05) {
      K.txt(g, 'c', 834, 272 + b3 * 0.6, 72, K.C.white, { f: MONO, sc: p11 });
    }

    // Bracket under 2 and 9 with "no shared prime" (60 px)
    const pBr = FK.prog(t, 1.60, 2.25, 'out3');
    if (pBr > 0.01) {
      const by = 678, lx = 110, rx = 478, mx = 294;
      K.line(g, lx, by, lx, by + 44, 10, K.C.bone, { a: pBr });
      K.line(g, rx, by, rx, by + 44, 10, K.C.bone, { a: pBr });
      K.line(g, lx, by + 44, rx, by + 44, 10, K.C.bone, { a: pBr });
      K.line(g, mx, by + 44, mx, by + 76, 10, K.C.bone, { a: pBr });

      const lblP = FK.prog(t, 1.78, 2.32, 'outBack');
      if (lblP > 0.01) {
        const bob = Math.sin(t * 2.8) * 4;
        K.tag(g, 'no shared prime', 316, 845 + bob, 520, 102, K.C.bone, 60, {
          border: 12, r: 22, sc: lblP, tc: K.C.ink,
        });
      }
    }
  };
})();
