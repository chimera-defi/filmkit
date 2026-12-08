// s22.js: Numbers too big to ever run (63-66 s)
// Ever-growing exponent tower of 2s climbing off the top of the frame (base 200 px, smaller 2s up-right, speed ramps);
// tiny stick figure on the ground looking up with a "!";
// lower-left label "computable in principle" (70 px, two lines). No "all atoms" bar.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';

  function drawStickFigure(g, K, x, groundY, lookUp, t) {
    const bob = Math.sin(t * 3.0) * 2;
    g.save();
    g.translate(x, groundY);

    // Legs
    K.line(g, -20, 0, 0, -48, 10, K.C.bone);
    K.line(g, 20, 0, 0, -48, 10, K.C.bone);
    // Torso (leans slightly back as tower grows)
    const lean = -8 * lookUp;
    K.line(g, 0, -48, lean, -98 + bob, 10, K.C.bone);
    // Arms (one pointing up-right toward tower)
    K.line(g, lean * 0.7, -84 + bob, lean - 24, -64 + bob, 9, K.C.bone);
    K.line(g, lean * 0.7, -84 + bob, lean + 30, -108 - 12 * lookUp + bob, 9, K.C.bone);
    // Round head
    K.dot(g, lean - 2, -122 + bob, 20, K.C.bone);

    g.restore();
  }

  window.SCENES.s22 = function (g, t, K) {
    const groundY = 945;

    // 1. Ground line
    K.line(g, 40, groundY, 1040, groundY, 8, K.C.chalk, { a: 0.75 });

    // 2. Lower-left card: "computable / in principle" (70 px, two lines)
    const lblP = FK.lerp(0.88, 1.0, FK.prog(t, 0.0, 0.45, 'outBack'));
    const lblBob = Math.sin(t * 2.2) * 4;
    g.save();
    g.translate(258, 790 + lblBob);
    g.rotate(-0.02);
    g.scale(lblP, lblP);
    K.card(g, 0, 0, 444, 196, K.C.cobalt, { border: 12, r: 22 });
    K.txt(g, 'computable', 0, -18, 70, K.C.white, { sh: false });
    K.txt(g, 'in principle', 0, 62, 70, K.C.mustard, { sh: false });
    g.restore();

    // 3. Stick figure on the ground looking up with a "!"
    const lookUp = FK.prog(t, 0.25, 1.6, 'out3');
    drawStickFigure(g, K, 542, groundY, lookUp, t);

    const bangP = FK.prog(t, 0.55, 0.95, 'outBack');
    if (bangP > 0.01) {
      const bangBob = Math.sin(t * 5.0) * 5;
      K.txt(g, '!', 542, groundY - 165 + bangBob, 84, K.C.orange, { sc: bangP });
    }

    // 4. Ever-growing exponent tower of 2s climbing off the top of the frame (speed ramps)
    // Pre-defined stepped climb up-right, then climbing straight off the top of the frame
    const steps = [
      { x: 685, y: 815, px: 200, w: 162, h: 206, col: K.C.orange, tc: K.C.ink, t0: -0.2 },
      { x: 785, y: 655, px: 152, w: 128, h: 160, col: K.C.mustard, tc: K.C.ink, t0: 0.22 },
      { x: 862, y: 520, px: 120, w: 104, h: 130, col: K.C.coral, tc: K.C.ink, t0: 0.62 },
      { x: 916, y: 405, px: 98, w: 88, h: 110, col: K.C.orange, tc: K.C.ink, t0: 0.94 },
      { x: 952, y: 306, px: 84, w: 78, h: 96, col: K.C.mustard, tc: K.C.ink, t0: 1.20 },
      { x: 974, y: 218, px: 74, w: 70, h: 86, col: K.C.coral, tc: K.C.ink, t0: 1.40 },
    ];

    // After t=1.55, evenly spaced exponent 2s march continuously upward from above steps[5] off the top
    const driftY = Math.sin(t * 2.5) * 4;
    for (let i = 0; i < steps.length; i++) {
      const s = steps[i];
      const p = i === 0 ? FK.lerp(0.9, 1.0, FK.prog(t, 0.0, 0.35, 'outBack')) : FK.prog(t, s.t0, s.t0 + 0.26, 'outBack');
      if (p <= 0.01) continue;
      const rot = (i % 2 === 0 ? -0.03 : 0.03) + Math.sin(t * 2.2 + i) * 0.012;
      g.save();
      g.translate(s.x, s.y + driftY * (1 - i * 0.05));
      g.rotate(rot);
      g.scale(p, p);
      K.card(g, 0, 0, s.w, s.h, s.col, { border: i < 2 ? 12 : 8, r: i < 2 ? 20 : 14 });
      K.txt(g, '2', 0, s.px * 0.34, s.px, s.tc, { f: MONO, sh: false });
      g.restore();
    }

    if (t > 1.50) {
      const elapsed = t - 1.50;
      const cols = [K.C.orange, K.C.mustard, K.C.coral];
      const spacing = 84;
      const travel = elapsed * 240 + elapsed * elapsed * 140; // speed ramps smoothly
      // Draw evenly-spaced train of 2s climbing cleanly from y=134 upward off-screen (no overlap)
      for (let k = 0; k < 24; k++) {
        const sy = 134 - travel + k * spacing;
        if (sy > 152 || sy < -90) continue;
        const pop = FK.clamp((152 - sy) / 36, 0, 1);
        const sx = 986 + (k % 2 === 0 ? -4 : 4);
        const rot = k % 2 === 0 ? -0.03 : 0.03;
        g.save();
        g.translate(sx, sy);
        g.rotate(rot);
        g.scale(pop, pop);
        K.card(g, 0, 0, 62, 74, cols[k % 3], { border: 7, r: 12 });
        K.txt(g, '2', 0, 22, 62, K.C.ink, { f: MONO, sh: false });
        g.restore();
      }
      // Upward motion streak lines near top-right
      for (let m = 0; m < 3; m++) {
        const ly = 240 - ((elapsed * 420 + m * 110) % 280);
        const lx = 918 + m * 68;
        K.line(g, lx, ly, lx, ly - 50, 5, K.C.mustard, { a: 0.65 });
      }
    }
  };
})();
