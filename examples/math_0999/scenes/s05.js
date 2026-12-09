// s05.js: Beat 4 (Ruler closer) — Zoom in between 0.999… and 1; gap -> 0.000… = 0; same point on the number line.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s05 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'outBack') => FK.prog(t, a, b, e);
    const MERGE = 3.2;

    // Header pill
    K.tag(g, 'ZOOM IN ON THE NUMBER LINE', 540, 122, 840, 82, C.slate, 40, { border: 7, r: 18, tc: C.ink });

    // Discrete zoom stages with smooth marker travel toward 1
    // Stage 0 (0.0-1.1): 0.9   | Gap = 0.1
    // Stage 1 (1.1-2.1): 0.99  | Gap = 0.01
    // Stage 2 (2.1-3.2): 0.999 | Gap = 0.001
    // Stage 3 (3.2+):    0.999… = 1 | Gap = 0.000… = 0
    const s1 = FK.prog(t, 1.0, 1.35, 'out3');
    const s2 = FK.prog(t, 2.0, 2.35, 'out3');
    const s3 = FK.prog(t, 2.95, MERGE, 'inOut3');
    const merged = t >= MERGE;

    const ry = 430, xLeft = 95, xRight = 985, xOne = 860;
    const xDot = 300 + 200 * s1 + 190 * s2 + (xOne - 690) * s3;

    // Machined ruler backdrop plate
    K.note(g, 540, ry, 930, 290, C.slate, { border: 9, r: 22 });

    // Ruler main axis & ticks
    K.line(g, xLeft + 25, ry, xRight - 25, ry, 8, C.ink, 1);
    for (let i = 0; i <= 16; i++) {
      const tx = 140 + i * 50;
      const major = i % 4 === 0;
      const h = major ? 34 : 18;
      K.line(g, tx, ry - h, tx, ry + h, major ? 5 : 3, 'rgba(244,241,234,0.45)', 1);
    }

    // Highlight gap segment between moving marker and 1
    if (!merged) {
      K.line(g, xDot, ry, xOne, ry, 14, C.coral, 1);
      // Bracket below gap
      const by = ry + 62;
      K.line(g, xDot, ry + 32, xDot, by, 5, C.coral, 1);
      K.line(g, xOne, ry + 32, xOne, by, 5, C.coral, 1);
      K.line(g, xDot, by, xOne, by, 5, C.coral, 1);
      const midX = (xDot + xOne) / 2;
      const gapShort = t < 1.15 ? '0.1' : t < 2.15 ? '0.01' : '0.001';
      K.txt(g, gapShort, midX, by + 50, 44, C.coral);
    }

    // Right point: 1 (orange marker)
    g.save();
    g.fillStyle = C.white;
    g.beginPath(); g.arc(xOne, ry, merged ? 34 : 24, 0, K.TAU); g.fill();
    g.fillStyle = merged ? C.green : C.orange;
    g.beginPath(); g.arc(xOne, ry, merged ? 25 : 17, 0, K.TAU); g.fill();
    g.restore();

    if (!merged) {
      // Moving left point: 0.9 -> 0.99 -> 0.999
      g.save();
      g.fillStyle = C.white;
      g.beginPath(); g.arc(xDot, ry, 24, 0, K.TAU); g.fill();
      g.fillStyle = C.sky;
      g.beginPath(); g.arc(xDot, ry, 17, 0, K.TAU); g.fill();
      g.restore();

      const lbl = t < 1.15 ? '0.9' : t < 2.15 ? '0.99' : '0.999';
      K.txt(g, lbl, xDot, ry - 52, 54, C.sky);
      K.txt(g, '1', xOne, ry - 52, 62, C.orange);
    } else {
      // Impact ring at merge point
      const dt = t - MERGE;
      if (dt < 0.55) {
        const rp = dt / 0.55;
        g.save();
        g.strokeStyle = `rgba(47,179,109,${(1 - rp) * 0.9})`;
        g.lineWidth = 10 * (1 - rp) + 2;
        g.beginPath(); g.arc(xOne, ry, 34 + rp * 110, 0, K.TAU); g.stroke();
        g.restore();
      }
      K.txt(g, '0.999… = 1', xOne - 140, ry - 58, 62, C.green);
      K.txt(g, 'ONE POINT', xOne - 140, ry + 95, 42, C.ink);
    }

    // Live Gap Readout Card
    if (!merged) {
      const gapText = t < 1.15 ? 'Gap  =  0.1' : t < 2.15 ? 'Gap  =  0.01' : 'Gap  =  0.001';
      K.tag(g, gapText, 540, 708, 820, 146, C.cobalt, 84, { border: 11, r: 22, tc: C.white });
    } else {
      const gp = 0.86 + 0.14 * P(MERGE, MERGE + 0.28, 'outBack');
      K.tag(g, 'Gap  =  0.000…  =  0', 540, 708, 880, 152, C.green, 74, { sc: gp, border: 12, r: 22 });
    }

    // Bottom punchline badge
    const bp = P(MERGE + 0.3, MERGE + 0.68, 'outBack');
    if (bp > 0.01) {
      K.tag(g, 'No number fits between them', 540, 898, 860, 102, C.coral, 50, { sc: bp, border: 9, r: 20 });
    } else {
      K.txt(g, 'Zooming in between 0.999… and 1', 540, 905, 44, 'rgba(244,241,234,0.75)');
    }
  };
})();
