// t02: Levent Alpöge's claim — a + b = c, name card, quote tag, pen arrow, HIS CLAIM tag.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, mono = 'DejaVu Sans Mono, monospace';
    const bob = Math.sin(t * 2.2) * 4;

    // Big hand-drawn 'a + b = c' at the top (visible at t=0, springs into place)
    const glyphs = [
      ['a', 180, C.orange], ['+', 360, C.ink], ['b', 540, C.cobalt],
      ['=', 720, C.ink], ['c', 900, C.ink],
    ];
    glyphs.forEach(([ch, x, col], i) => {
      const p = P(i * 0.05, 0.42 + i * 0.05, 'outBack');
      const sc = 0.78 + 0.22 * p;
      const dy = Math.sin(t * 2.4 + i * 0.9) * 3.5;
      K.txt(g, ch, x, 315 + dy, 224, col, { f: mono, sc });
    });
    // Pen underline under the sum (late drift/emphasis)
    K.line(g, 130, 358, 950, 355, 11, C.orange, P(2.05, 2.75, 'out3'), 12, { amp: 4 });

    // Pen arrow from the name card up to the sum
    K.arrow(g, 535, 484, 540, 376, 11, C.ink, P(0.82, 1.38, 'inOut3'), 19, { amp: 2.5 });

    // Mustard name card: Levent Alpöge / mathematician at Anthropic
    const np = P(0.42, 0.92, 'outBack');
    if (np > 0.01) {
      g.save();
      g.translate(540, 595 + bob);
      g.rotate(-0.022);
      g.scale(np, np);
      K.note(g, 0, 0, 910, 206, C.mustard, { lw: 8, off: 10, id: 23 });
      K.txt(g, 'Levent Alpöge', 0, -10, 84, C.ink);
      K.txt(g, 'mathematician at Anthropic', 0, 62, 56, C.ink, { w: 700 });
      g.restore();
    }

    // White quote note (no speech bubble), slightly rotated
    const qp = P(1.15, 1.65, 'outBack');
    if (qp > 0.01) {
      g.save();
      g.translate(540, 860 - bob * 0.8);
      g.rotate(0.026);
      g.scale(qp, qp);
      K.note(g, 0, 0, 820, 196, C.white, { lw: 7, off: 9, id: 31 });
      K.hl(g, 0, -24, 620, 68, C.mustard, P(1.85, 2.45, 'out3'), 0.78);
      K.txt(g, '"heavily heavily', 0, -8, 62, C.ink);
      K.txt(g, 'using Claude"', 0, 64, 62, C.ink);
      g.restore();
    }

    // Coral tag: HIS CLAIM
    const cp = P(1.55, 2.02, 'outBack');
    if (cp > 0.01) {
      K.tag(g, 'THE CLAIM', 810, 92 + Math.sin(t * 2.1 + 1.2) * 3, 396, 94, C.coral, 58, {
        rot: 0.055, sc: cp, lw: 7, off: 8, id: 41,
      });
    }
  };
})();
