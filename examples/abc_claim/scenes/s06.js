// s06_b.js: Multiply each prime once: 66 (15-18 s)
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';
  const VIOLET = '#6a3fd0';
  const P = (t, a, b, e) => FK.prog(t, a, b, e);

  function chip(g, K, s, x, y, w, h, col, px, sc, a) {
    if (sc <= 0.01) return;
    g.save(); g.globalAlpha = a; K.tag(g, s, x, y, w, h, col, px, { border: 10, r: 20, sc, f: MONO }); g.restore();
  }

  window.SCENES.s06 = function (g, t, K) {
    const bob = Math.sin(t * 2.5) * 5;
    // number tiles
    const T = [[190, '2', K.C.orange, 0], [540, '9', K.C.forest, 0.12], [890, '11', K.C.cobalt, 0.24]];
    T.forEach(([x, s, col, d], i) => {
      const sc = FK.lerp(0.88, 1, P(t, d, d + 0.45, 'outBack'));
      g.save(); g.translate(x, 190 + bob * (i % 2 ? -1 : 1)); g.rotate((i - 1) * 0.03); g.scale(sc, sc);
      K.card(g, 0, 0, 250, 190, col, { border: 14, r: 24 });
      K.txt(g, s, 0, 240 * 0.34, 210 - (s === '11' ? 20 : 0), K.ink(col), { f: MONO, sh: false });
      g.restore();
    });
    // connectors
    const pc = P(t, 0.55, 0.95, 'out3');
    [190, 540, 890].forEach(x => K.line(g, x, 300, x, 300 + 40 * pc, 10, K.C.bone, { a: pc }));

    // prime chips row
    const pp = P(t, 0.6, 1.15, 'outBack');
    const strike = P(t, 1.3, 1.7, 'out3');
    const slide = P(t, 1.8, 2.3, 'inOut3');
    const rowY = FK.lerp(410, 495, slide);
    const L = FK.lerp;
    chip(g, K, '2', L(190, 305, slide), rowY, 120, 120, K.C.orange, 90, pp, 1);
    chip(g, K, '3', L(440, 495, slide), rowY, 120, 120, K.C.forest, 90, pp, 1);
    chip(g, K, '11', L(890, 745, slide), rowY, 190, 120, K.C.cobalt, 90, pp, 1);
    // split x between the two 3s, then it moves out as the second 3 leaves
    const xa = pp * (1 - slide);
    if (xa > 0.02) K.txt(g, '\u00d7', 540, rowY + 30, 72, K.C.white, { f: MONO, a: xa });
    // second 3: struck, fades, gone
    const a3 = (1 - 0.8 * strike) * (1 - slide);
    if (a3 > 0.01) {
      chip(g, K, '3', 640, rowY, 120, 120, K.C.forest, 90, pp, a3);
      if (strike > 0.01) K.line(g, 640 - 62 * strike, rowY + 62 * strike, 640 + 62 * strike, rowY - 62 * strike, 14, K.C.coral, { a: 1 - slide });
    }
    // x signs between the fused primes
    const xf = P(t, 2.0, 2.35, 'out3');
    if (xf > 0.01) {
      K.txt(g, '\u00d7', 400, rowY + 30, 72, K.C.white, { f: MONO, a: xf });
      K.txt(g, '\u00d7', 595, rowY + 30, 72, K.C.white, { f: MONO, a: xf });
    }
    // stamp 66
    const ps = P(t, 2.2, 2.7, 'outBack');
    if (ps > 0.01) {
      const cy = 810 + Math.sin(t * 2.5) * 5;
      g.save(); g.translate(600, cy); g.scale(ps, ps); g.rotate(-0.05);
      K.ring(g, 0, 0, 205, 10, K.C.mustard, 1);
      K.card(g, 0, 0, 330, 190, VIOLET, { border: 14, r: 28 });
      K.txt(g, '66', 0, 240 * 0.34, 240, K.C.white, { f: MONO, sh: false });
      g.restore();
      K.tag(g, 'rad =', 170, cy - 5, 270, 100, K.C.bone, 70, { border: 10, r: 22, sc: ps, tc: K.C.ink, f: MONO });
    }
  };
})();
