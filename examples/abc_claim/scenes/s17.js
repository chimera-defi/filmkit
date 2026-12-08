// s17.js: Will a sequence ever hit zero? / Skolem problem (48-51 s)
// Row of 6 numbered tiles (1, 1, 2, 3, 5, 8) popping in left to right with curved "+" rule arrows,
// label "Skolem problem" (64 px) at top, "a fixed rule" (70 px), and a big red "0 ?" tile that rocks.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';

  function drawCurvedHop(g, K, x0, x1, y, h, p) {
    if (p <= 0.01) return;
    const xm = (x0 + x1) * 0.5;
    const ym = y - h;
    // Sample quadratic bezier up to parameter p
    const steps = 18;
    g.save();
    g.strokeStyle = K.C.mustard;
    g.lineWidth = 8;
    g.lineCap = 'round';
    g.beginPath();
    for (let s = 0; s <= steps; s++) {
      const u = (s / steps) * p;
      const inv = 1 - u;
      const px = inv * inv * x0 + 2 * inv * u * xm + u * u * x1;
      const py = inv * inv * y + 2 * inv * u * ym + u * u * y;
      if (s === 0) g.moveTo(px, py); else g.lineTo(px, py);
    }
    g.stroke();

    // Arrowhead at end
    if (p > 0.7) {
      const a = Math.atan2(y - ym, x1 - xm);
      const u = p, inv = 1 - u;
      const ex = inv * inv * x0 + 2 * inv * u * xm + u * u * x1;
      const ey = inv * inv * y + 2 * inv * u * ym + u * u * y;
      const L = 18;
      g.fillStyle = K.C.mustard;
      g.beginPath();
      g.moveTo(ex + Math.cos(a) * L * 0.4, ey + Math.sin(a) * L * 0.4);
      g.lineTo(ex + Math.cos(a + 2.4) * L, ey + Math.sin(a + 2.4) * L);
      g.lineTo(ex + Math.cos(a - 2.4) * L, ey + Math.sin(a - 2.4) * L);
      g.closePath();
      g.fill();
    }
    g.restore();

    // Small "+" badge at apex of arc
    if (p > 0.55) {
      const bp = FK.clamp((p - 0.55) / 0.35, 0, 1);
      K.dot(g, xm, y - h * 0.54, 22 * bp, K.C.orange);
      K.txt(g, '+', xm, y - h * 0.54 + 13 * bp, 38 * bp, K.C.ink, { f: MONO, sh: false });
    }
  }

  window.SCENES.s17 = function (g, t, K) {
    const topBob = Math.sin(t * 2.2) * 4;

    // Top tag: "Skolem problem" (64 px) — visible from t=0
    const skSc = FK.lerp(0.92, 1.0, FK.prog(t, 0.0, 0.38, 'outBack'));
    K.tag(g, 'Skolem problem', 540, 118 + topBob, 610, 102, K.C.cobalt, 64, {
      rot: -0.018, sc: skSc, border: 12, r: 22, tc: K.C.white,
    });

    // Label: "a fixed rule" (70 px)
    const ruleP = FK.prog(t, 0.30, 0.72, 'outBack');
    if (ruleP > 0.01) {
      K.txt(g, 'a fixed rule', 540, 278 + topBob * 0.7, 70, K.C.mustard, { sc: ruleP });
    }

    // Row of 6 numbered tiles: 1, 1, 2, 3, 5, 8 (size 128x142, border 10 -> 148x162)
    const nums = ['1', '1', '2', '3', '5', '8'];
    const rowY = 472;
    const xs = [105, 279, 453, 627, 801, 975];

    // Curved "+" arrows hopping from tile to tile above the row
    for (let i = 0; i < nums.length - 1; i++) {
      const hp = FK.prog(t, 0.25 + i * 0.16, 0.58 + i * 0.16, 'out3');
      drawCurvedHop(g, K, xs[i] + 18, xs[i + 1] - 18, rowY - 94, 72, hp);
    }

    // Draw the 6 tiles (tile 0 visible at t=0)
    for (let i = 0; i < nums.length; i++) {
      const p = i === 0
        ? FK.lerp(0.88, 1.0, FK.prog(t, 0.0, 0.35, 'outBack'))
        : FK.prog(t, 0.14 + (i - 1) * 0.16, 0.48 + (i - 1) * 0.16, 'outBack');
      if (p <= 0.01) continue;
      const b = Math.sin(t * 2.6 + i * 0.85) * 5;
      const rot = (i % 2 === 0 ? -0.025 : 0.025) + Math.sin(t * 1.9 + i) * 0.008;
      K.tag(g, nums[i], xs[i], rowY + b, 128, 142, K.C.bone, 96, {
        f: MONO, border: 10, r: 20, sc: p, rot, tc: K.C.ink,
      });
    }

    // Ellipsis + dashed arrow leading from the sequence down to the big red "0 ?" tile
    const leadP = FK.prog(t, 1.15, 1.55, 'out3');
    if (leadP > 0.01) {
      // Three dots under tile 8 curving toward center
      const dots = [
        { x: 945, y: 618 },
        { x: 890, y: 668 },
        { x: 825, y: 710 },
      ];
      for (let i = 0; i < dots.length; i++) {
        const dp = FK.clamp((leadP - i * 0.22) / 0.4, 0, 1);
        if (dp > 0.01) K.dot(g, dots[i].x, dots[i].y, 12 * dp, K.C.chalk);
      }
      if (leadP > 0.65) {
        const ap = (leadP - 0.65) / 0.35;
        K.arrow(g, 800, 728, FK.lerp(800, 748, ap), FK.lerp(728, 764, ap), 10, K.C.coral);
      }
    }

    // Big red "0 ?" tile that rocks (hanging question)
    const qP = FK.prog(t, 1.42, 1.92, 'outBack');
    if (qP > 0.01) {
      const rock = Math.sin((t - 1.42) * 7.5) * 0.065 * Math.exp(-Math.max(0, t - 1.8) * 0.6)
                 + Math.sin(t * 3.1) * 0.025;
      const qBob = Math.sin(t * 2.5 + 1.2) * 6;
      g.save();
      g.translate(540, 822 + qBob);
      g.rotate(rock);
      g.scale(qP, qP);
      K.card(g, 0, 0, 350, 224, K.C.oxblood, { border: 16, r: 28 });
      K.txt(g, '0', -64, 58, 158, K.C.white, { f: MONO, sh: false });
      K.txt(g, '?', 74, 58, 158, K.C.mustard, { f: MONO, sh: false });
      g.restore();
    }
  };
})();
