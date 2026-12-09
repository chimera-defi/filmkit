// v08.js: 12 of the 41 Lean files live in the Vojta / Bombieri-Lang / Faltings / Shafarevich / Lang-Silverman cluster.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v08 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;
    K.dust(g, t, 36);

    // Big counter header: 12 / 41 LEAN FILES
    K.tag(g, '12 OF 41 LEAN FILES', 540, 110, 760, 92, C.cobalt, 54, { border: 10 });

    // 41-tile grid (7 cols x 6 rows = 42, hide last slot => 41 tiles)
    const cols = 7, cw = 114, ch = 56, gx = 16, gy = 12;
    const x0 = 540 - ((cols - 1) * (cw + gx)) / 2;
    const y0 = 222;
    for (let i = 0; i < 41; i++) {
      const r = Math.floor(i / cols), c = i % cols;
      const x = x0 + c * (cw + gx), y = y0 + r * (ch + gy);
      const isHit = i < 12;
      const litP = isHit ? ob(cl((t - 0.15 - i * 0.08) / 0.3)) : 1;
      const col = isHit ? (i < 4 ? C.violet : i < 8 ? C.green : C.orange) : '#2a2d36';
      K.note(g, x, y, cw, ch, col, { border: isHit ? 5 : 3, bc: isHit ? C.white : '#4a4e5c', r: 11, sc: isHit ? (0.85 + 0.15 * litP) : 1 });
      if (isHit) {
        K.txt(g, String(i + 1), x, y + 11, 30, K.ink(col));
      }
    }

    // Five filename chips below the grid with ample margin above caption
    const files = [
      { name: 'VojtaConjecture',       x: 295, y: 695, w: 440, col: C.violet,  t0: 1.4 },
      { name: 'BombieriLang*',         x: 785, y: 695, w: 410, col: C.green,   t0: 1.7 },
      { name: 'EffectiveFaltings*',    x: 280, y: 800, w: 420, col: C.cobalt,  t0: 2.0 },
      { name: 'EffectiveShafarevich*', x: 760, y: 800, w: 460, col: C.orange,  t0: 2.3 },
    ];
    files.forEach(f => {
      const p = ob(cl((t - f.t0) / 0.35));
      if (p > 0.01) {
        K.tag(g, f.name, f.x, f.y, f.w, 76, f.col, 32, { sc: p, border: 8, f: 'monospace' });
      }
    });
    const pLS = ob(cl((t - 2.6) / 0.35));
    if (pLS > 0.01) {
      K.tag(g, '+ LangSilverman*', 540, 902, 440, 70, C.mustard, 32, { sc: pLS, border: 7, f: 'monospace' });
    }
  };
})();
