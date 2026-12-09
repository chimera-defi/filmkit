// s04.js: Beat 3 — 3/3 = 0.999… and 3/3 = 1 snap together into 0.999… = 1 with a boom at t = 2.0 s.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s04 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'outBack') => FK.prog(t, a, b, e);
    const SNAP = 2.0;

    // Impact micro-shake right after t = 2.0 s
    let sx = 0, sy = 0;
    if (t >= SNAP && t < SNAP + 0.4) {
      const dt = t - SNAP, env = Math.exp(-dt * 12);
      sx = Math.sin(dt * 95) * 14 * env;
      sy = Math.cos(dt * 78) * 10 * env;
    }

    g.save();
    g.translate(sx, sy);
    K.scoreBar(g, 3, '3/3');

    if (t < SNAP) {
      // Two cards face off, then slam inward from t = 1.72 -> 2.0
      const slam = FK.prog(t, 1.72, SNAP, 'in3');
      const lx = 280 + (540 - 280) * slam;
      const rx = 800 - (800 - 540) * slam;
      const rot = 0.03 * (1 - slam);

      // Left card: 3 × 0.333… = 0.999…
      K.note(g, lx, 470, 415, 290, C.green, { border: 11, r: 22, rot: -rot });
      K.txt(g, '3 × 0.333…', lx, 412, 54, C.dark);
      K.txt(g, '= 0.999…', lx, 540, 82, C.dark);

      // Right card: 3/3 = 1
      K.note(g, rx, 470, 415, 290, C.orange, { border: 11, r: 22, rot: rot });
      K.txt(g, '3/3 =', rx, 412, 58, C.dark);
      K.txt(g, '1', rx, 558, 136, C.dark);

      // Sub-labels fade out as they slam
      const subA = 1 - slam;
      if (subA > 0.02) {
        K.txt(g, 'sum of decimals', 280, 720, 44, C.ink, { a: subA });
        K.txt(g, 'three thirds = whole', 800, 720, 44, C.ink, { a: subA });
      }
    } else {
      // Expanding crisp impact ring
      const dt = t - SNAP;
      if (dt < 0.5) {
        const rp = dt / 0.5;
        g.save();
        g.strokeStyle = `rgba(247,244,236,${(1 - rp) * 0.85})`;
        g.lineWidth = 14 * (1 - rp) + 2;
        g.beginPath(); g.arc(540, 470, 140 + rp * 420, 0, K.TAU); g.stroke();
        g.restore();
      }

      // Unified hero card snaps in with outBack punch
      const punch = 0.84 + 0.16 * P(SNAP, SNAP + 0.28, 'outBack');
      K.tag(g, '0.999… = 1', 540, 470, 910, 300, C.mustard, 134, { sc: punch, border: 14, r: 26 });

      // Confirmation badge below
      const bp = P(SNAP + 0.35, SNAP + 0.72, 'outBack');
      if (bp > 0.01) {
        K.tag(g, 'Same sum. Same number.', 540, 775, 790, 112, C.cobalt, 54, { sc: bp, border: 9, r: 20, tc: C.white });
      }
    }
    g.restore();
  };
})();
