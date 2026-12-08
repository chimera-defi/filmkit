// s08.js: One huge constant, K (21-24 s)
// Exponent tower of three 2s (220px, 150px, 100px) + mono 12n+90 (64px) on top,
// built base-first with squash pops, K = (160px) at left, crisp expanding rings behind,
// whole tower shaking slightly at the end.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';

  function popSquash(t, t0, dur) {
    const u = FK.clamp((t - t0) / dur, 0, 1);
    if (u <= 0) return { sc: 0, sx: 1, sy: 1 };
    const sc = FK.ease.outBack(u);
    const wave = Math.sin(u * Math.PI * 2) * (1 - u);
    return { sc, sx: 1 + 0.14 * wave, sy: 1 - 0.14 * wave };
  }

  function drawTier(g, K, x, y, w, h, col, text, px, pop, rot) {
    if (pop.sc <= 0.01) return;
    g.save();
    g.translate(x, y);
    g.rotate(rot);
    g.scale(pop.sc * pop.sx, pop.sc * pop.sy);
    K.card(g, 0, 0, w, h, col, { border: 14, r: 24 });
    K.txt(g, text, 0, px * 0.34, px, K.ink(col), { f: MONO, sh: false });
    g.restore();
  }

  window.SCENES.s08 = function (g, t, K) {
    // Crisp geometric expanding rings behind the tower (no blur/glow)
    const ringGrow = FK.prog(t, 0.0, 2.6, 'out3');
    const rcx = 600, rcy = 510;
    for (let i = 0; i < 4; i++) {
      const r = (130 + i * 125) * FK.lerp(0.62, 1.06, ringGrow) + Math.sin(t * 2.5 + i) * 6;
      const a = (0.28 - i * 0.05) * FK.clamp(ringGrow * 1.4, 0.3, 1);
      K.ring(g, rcx, rcy, r, 6 - i, i % 2 === 0 ? K.C.orange : K.C.brass, a);
    }

    // End shake for the whole tower (huge!)
    const shakeEnv = FK.prog(t, 2.08, 2.45, 'out3');
    const shakeX = Math.sin(t * 46) * 7 * shakeEnv;
    const shakeY = Math.cos(t * 59) * 5 * shakeEnv;
    const slowBob = Math.sin(t * 2.6) * 5;

    g.save();
    g.translate(shakeX, shakeY + slowBob);

    // Base 2 (220 px) — already on screen at t=0, pops to full scale
    const pBase = t < 0.38
      ? { sc: FK.lerp(0.76, 1.0, FK.prog(t, 0.0, 0.38, 'outBack')), sx: 1, sy: 1 }
      : { sc: 1, sx: 1, sy: 1 };
    drawTier(g, K, 468, 760, 214, 266, K.C.orange, '2', 220, pBase, -0.025);

    // Middle 2 (150 px) up-right
    const pMid = popSquash(t, 0.42, 0.46);
    drawTier(g, K, 636, 520, 158, 192, K.C.oxblood, '2', 150, pMid, 0.028);

    // Upper 2 (100 px) up-right
    const pTop = popSquash(t, 0.86, 0.46);
    drawTier(g, K, 762, 336, 122, 144, K.C.cobalt, '2', 100, pTop, -0.025);

    // Exponent 12n+90 (64 px mono) at top
    const pExp = popSquash(t, 1.30, 0.48);
    drawTier(g, K, 822, 166, 316, 102, K.C.mustard, '12n+90', 64, pExp, 0.02);

    // Crisp stepped guide lines connecting the exponent staircase
    const pGuide = FK.prog(t, 0.9, 1.7, 'out3');
    if (pGuide > 0.01) {
      K.line(g, 580, 625, 620, 625, 6, K.C.chalk, { a: 0.45 * pGuide });
      K.line(g, 720, 422, 750, 422, 6, K.C.chalk, { a: 0.45 * pGuide });
    }

    g.restore();

    // Big "K =" at the left (160 px)
    const pK = FK.prog(t, 1.65, 2.12, 'outBack');
    if (pK > 0.01) {
      const kBob = Math.sin(t * 2.6 + 1.2) * 5;
      const ky = 816 + kBob + shakeY * 0.4;
      K.txt(g, 'K', 124, ky, 160, K.C.white, { f: MONO, sc: pK });
      K.txt(g, '=', 256, ky, 152, K.C.white, { f: MONO, sc: pK });
    }
  };
})();
