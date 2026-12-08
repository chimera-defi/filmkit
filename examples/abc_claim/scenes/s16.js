// s16.js: Vojta's is stronger than abc (45-48 s)
// One big violet disc "Vojta" (130 px, centre-top) with THREE sibling discs inside it side by side (not nested):
// teal "abc-type" (72 px), amber "Faltings" (64 px), green "Bombieri-Lang" (56 px, two lines);
// each pops in 0.3 s apart, outer ring pulses; all labels inside their disc and legible.
(() => {
  window.SCENES = window.SCENES || {};
  const VIOLET = '#5e3c99';
  const TEAL = '#1c6e6b';
  const CREAM = '#f7f4ec';

  function drawDisc(g, K, cx, cy, r, col, border, sc) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(cx, cy);
    g.scale(sc, sc);

    // Hard offset shadow
    g.beginPath();
    g.arc(10, 14, r + border, 0, K.TAU);
    g.fillStyle = 'rgba(0,0,0,0.48)';
    g.fill();

    // Cream die-cut border
    if (border > 0) {
      g.beginPath();
      g.arc(0, 0, r + border, 0, K.TAU);
      g.fillStyle = CREAM;
      g.fill();
    }

    // Flat disc fill + crisp top-to-bottom card sheen
    g.beginPath();
    g.arc(0, 0, r, 0, K.TAU);
    g.fillStyle = col;
    g.fill();

    g.save();
    g.beginPath();
    g.arc(0, 0, r, 0, K.TAU);
    g.clip();
    const sheen = g.createLinearGradient(0, -r, 0, r);
    sheen.addColorStop(0, 'rgba(255,255,255,0.22)');
    sheen.addColorStop(0.5, 'rgba(255,255,255,0)');
    sheen.addColorStop(1, 'rgba(0,0,0,0.16)');
    g.fillStyle = sheen;
    g.fillRect(-r, -r, r * 2, r * 2);
    g.restore();

    g.restore();
  }

  window.SCENES.s16 = function (g, t, K) {
    const cx = 540, cy = 502, R = 442;
    const bigBob = Math.sin(t * 2.1) * 5;
    const bigSc = FK.lerp(0.90, 1.0, FK.prog(t, 0.0, 0.42, 'outBack'));

    // Pulsing outer ring around the big violet disc
    const pulse = (t * 0.85) % 1;
    const pr = (R + 18) * bigSc + pulse * 30;
    const pa = (1 - pulse) * 0.75;
    K.ring(g, cx, cy + bigBob, pr, 8, K.C.mustard, pa);

    // Secondary steady crisp outer accent ring breathing slightly
    const ringSc = 1 + 0.014 * Math.sin(t * 4.2);
    K.ring(g, cx, cy + bigBob, (R + 26) * bigSc * ringSc, 5, CREAM, 0.45);

    // Big violet disc: Vojta — visible from t=0
    drawDisc(g, K, cx, cy + bigBob, R, VIOLET, 16, bigSc);
    K.txt(g, 'Vojta', cx, cy + bigBob - 242 * bigSc, 130, K.C.white, { sc: bigSc });

    // Three sibling discs sitting inside Vojta side by side (shallow arc so all three are huge and non-overlapping)
    const kids = [
      {
        dx: -242, dy: -4, r: 158, col: TEAL, tc: K.C.white,
        lines: ['abc-type'], px: 60, t0: 0.45,
      },
      {
        dx: 0, dy: 248, r: 154, col: K.C.mustard, tc: K.C.ink,
        lines: ['Faltings'], px: 64, t0: 0.75,
      },
      {
        dx: 242, dy: -4, r: 158, col: K.C.green, tc: K.C.ink,
        lines: ['Bombieri-', 'Lang'], px: 56, t0: 1.05,
      },
    ];

    for (let i = 0; i < kids.length; i++) {
      const kd = kids[i];
      const p = FK.prog(t, kd.t0, kd.t0 + 0.42, 'outBack');
      if (p <= 0.01) continue;
      const kBob = Math.sin(t * 2.6 + i * 1.4) * 5;
      const kx = cx + kd.dx * bigSc;
      const ky = cy + bigBob + kd.dy * bigSc + kBob;

      drawDisc(g, K, kx, ky, kd.r, kd.col, 11, p);

      g.save();
      g.translate(kx, ky);
      g.scale(p, p);
      if (kd.lines.length === 1) {
        K.txt(g, kd.lines[0], 0, kd.px * 0.35, kd.px, kd.tc, { sh: false });
      } else {
        K.txt(g, kd.lines[0], 0, -10, kd.px, kd.tc, { sh: false });
        K.txt(g, kd.lines[1], 0, 50, kd.px, kd.tc, { sh: false });
      }
      g.restore();
    }
  };
})();
