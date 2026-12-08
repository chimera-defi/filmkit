// s11.js: Old: finitely many. No bound. (30-33 s)
// Long number line with solution dots drifting rightward into crisp layered graphic fog strips
// where they vanish; big label "finitely many" (110 px) above, huge red "?" (300 px) in the fog,
// and sign "bound: none" (64 px) below.
(() => {
  window.SCENES = window.SCENES || {};

  window.SCENES.s11 = function (g, t, K) {
    const lineY = 560;

    // Big top label "finitely many" (110 px) — already on screen at t=0
    const pTop = FK.lerp(0.92, 1.0, FK.prog(t, 0.0, 0.42, 'outBack'));
    const topBob = Math.sin(t * 2.3) * 5;
    K.tag(g, 'finitely many', 540, 178 + topBob, 850, 148, K.C.cobalt, 108, {
      border: 14, r: 24, sc: pTop,
    });

    // Number line + tick marks
    K.arrow(g, 64, lineY, 1018, lineY, 10, K.C.bone);
    for (let x = 110; x <= 960; x += 85) {
      K.line(g, x, lineY - 22, x, lineY + 22, 6, K.C.chalk, { a: 0.65 });
    }

    // Solution dots appearing along the line and drifting rightward into the fog bank
    const dots = [
      { x0: 118, t0: -0.4 },
      { x0: 214, t0: -0.2 },
      { x0: 326, t0: 0.0 },
      { x0: 416, t0: 0.35 },
      { x0: 518, t0: 0.72 },
      { x0: 604, t0: 1.08 },
      { x0: 696, t0: 1.44 },
      { x0: 782, t0: 1.80 },
    ];
    const drift = t * 44;

    for (let i = 0; i < dots.length; i++) {
      const d = dots[i];
      const sc = d.t0 < 0 ? 1 : FK.prog(t, d.t0, d.t0 + 0.34, 'outBack');
      if (sc <= 0.01) continue;
      const x = d.x0 + drift;
      // Fade out smoothly as dots enter the right fog zone (x 640..900)
      const fogFade = 1 - FK.clamp((x - 630) / 250, 0, 1);
      if (fogFade <= 0.02) continue;
      const r = 24 * sc;
      g.save();
      g.globalAlpha = fogFade;
      K.dot(g, x, lineY, r + 5, K.C.bone, { sh: 0 });
      K.dot(g, x, lineY, r, K.C.orange);
      g.restore();
    }

    // Crisp layered graphic "fog / unknown" stepped bank on the right (x 620..1080, zero blur)
    const stripXs = [620, 695, 770, 845, 920, 995];
    const stripAlphas = [0.10, 0.16, 0.22, 0.28, 0.34, 0.42];
    const fogSlide = Math.sin(t * 1.8) * 6;
    for (let i = 0; i < stripXs.length; i++) {
      const sx = stripXs[i] + fogSlide * (i % 2 === 0 ? 1 : -0.6);
      g.save();
      g.fillStyle = K.C.chalk;
      g.globalAlpha = stripAlphas[i];
      g.fillRect(sx, 332, 1080 - sx, 436);
      g.restore();
    }
    // Crisp dashed boundary line at start of unknown zone
    K.line(g, 620, 336, 620, 764, 8, K.C.chalk, { dash: [18, 14], a: 0.75 });

    // Giant red/coral "?" (300 px) hovering in the fog zone
    const pQ = FK.prog(t, 0.45, 1.02, 'outBack');
    if (pQ > 0.01) {
      const qBob = Math.sin(t * 2.9) * 10;
      const qRot = Math.sin(t * 2.1) * 0.04;
      K.txt(g, '?', 852, 654 + qBob, 300, K.C.coral, { sc: pQ, rot: qRot });
    }

    // Sign "bound: none" (64 px) below
    const pSign = FK.prog(t, 1.15, 1.70, 'outBack');
    if (pSign > 0.01) {
      const sBob = Math.sin(t * 2.5 + 1.2) * 5;
      K.tag(g, 'bound: none', 368, 876 + sBob, 540, 108, K.C.oxblood, 64, {
        border: 12, r: 22, sc: pSign,
      });
    }
  };
})();
