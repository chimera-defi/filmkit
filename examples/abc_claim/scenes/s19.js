// s19.js: Riemann hypothesis claimed, every field (54-57 s)
// Horizontal ribbon number line, bold vertical dashed amber critical line,
// zeros gliding and snapping onto the line with a thump, 3 stacked "number field" tags
// lighting up in turn with a check, big violet "RH" behind, and "Artin" / "Dedekind" chips.
(() => {
  window.SCENES = window.SCENES || {};
  const VIOLET = '#8c6ec0';
  const AMBER = '#f2a33a';

  function drawCheck(g, K, cx, cy, r, sc) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(cx, cy);
    g.scale(sc, sc);
    // Hard shadow + cream ring + green circle
    K.dot(g, 0, 0, r + 6, '#f7f4ec');
    K.dot(g, 0, 0, r, K.C.mustard, { sh: 0 });
    // Crisp vector checkmark
    K.line(g, -r * 0.42, r * 0.04, -r * 0.10, r * 0.36, 9, K.C.white);
    K.line(g, -r * 0.10, r * 0.36, r * 0.46, -r * 0.32, 9, K.C.white);
    g.restore();
  }

  window.SCENES.s19 = function (g, t, K) {
    const critX = 760;
    const axisY = 485;
    const drift = Math.sin(t * 2.2) * 5;

    // 1. Big violet "RH" behind the critical line (already on screen at t=0)
    const rhSc = FK.lerp(0.92, 1.0, FK.prog(t, 0.0, 0.55, 'outBack'));
    K.txt(g, 'RH', critX + 10, axisY + 95 + drift * 0.6, 240, VIOLET, {
      sc: rhSc, a: 0.66,
    });

    // 2. Horizontal ribbon number line crossing the critical line
    const ribP = FK.lerp(0.35, 1.0, FK.prog(t, 0.0, 0.5, 'out3'));
    const ribL = critX - 245 * ribP;
    const ribR = critX + 260 * ribP;
    // Ribbon bar with dark shadow and bone fill
    K.line(g, ribL + 6, axisY + 8, ribR + 6, axisY + 8, 28, 'rgba(0,0,0,0.45)', { cap: 'butt' });
    K.line(g, ribL, axisY, ribR, axisY, 28, K.C.bone, { cap: 'butt' });
    K.line(g, ribL, axisY, ribR, axisY, 8, K.C.cobalt, { cap: 'butt' });
    // Tick marks along number line
    for (let i = -2; i <= 2; i++) {
      const tx = critX + i * 95;
      if (tx >= ribL + 10 && tx <= ribR - 10) {
        K.line(g, tx, axisY - 22, tx, axisY + 22, 7, K.C.bone);
      }
    }

    // 3. Bold vertical dashed amber "critical line"
    const dashOffset = (t * 48) % 52;
    g.save();
    g.strokeStyle = AMBER;
    g.lineWidth = 14;
    g.lineCap = 'round';
    g.setLineDash([28, 24]);
    g.lineDashOffset = -dashOffset;
    g.beginPath();
    g.moveTo(critX, 140);
    g.lineTo(critX, 760);
    g.stroke();
    g.restore();

    // Label at top of critical line
    K.txt(g, 'critical line', critX, 110 + drift * 0.4, 56, AMBER);

    // 4. Dots (zeros) gliding down and snapping onto the critical line with a thump
    const zeros = [
      { y0: 150, y1: 235, xOff: -120, t0: 0.0, t1: 0.42 },
      { y0: 210, y1: 335, xOff: 135, t0: 0.25, t1: 0.78 },
      { y0: 320, y1: 430, xOff: -130, t0: 0.58, t1: 1.12 },
      { y0: 440, y1: 555, xOff: 125, t0: 0.90, t1: 1.45 },
      { y0: 540, y1: 650, xOff: -115, t0: 1.22, t1: 1.78 },
      { y0: 625, y1: 725, xOff: 110, t0: 1.52, t1: 2.08 },
    ];

    for (let i = 0; i < zeros.length; i++) {
      const z = zeros[i];
      if (t < z.t0 - 0.15) continue;
      const p = FK.prog(t, z.t0, z.t1, 'out3');
      const snapAge = t - z.t1;
      const snapped = snapAge >= 0;
      const bob = snapped ? Math.sin(t * 2.8 + i * 1.1) * 4 : 0;
      const zx = FK.lerp(critX + z.xOff, critX, p);
      const zy = FK.lerp(z.y0, z.y1, p) + bob;

      // Expanding thump ring right after snap
      if (snapped && snapAge < 0.45) {
        const rp = snapAge / 0.45;
        K.ring(g, critX, zy, 20 + 44 * rp, 7 * (1 - rp) + 2, AMBER, 1 - rp);
      }

      // Squash/pop on snap
      let r = 20;
      if (snapped && snapAge < 0.28) {
        const u = snapAge / 0.28;
        r = 20 * (1 + 0.35 * Math.sin(u * Math.PI));
      }
      K.dot(g, zx, zy, r + 5, '#f7f4ec');
      K.dot(g, zx, zy, r, snapped ? K.C.orange : K.C.mustard, { sh: 0 });
    }

    // 5. Stack of 3 tags on the left reading "number field" (70 px), lighting up in turn with a check
    const tags = [
      { y: 245, rot: -0.025, litAt: 0.45 },
      { y: 425, rot: 0.02, litAt: 1.05 },
      { y: 605, rot: -0.018, litAt: 1.65 },
    ];
    for (let i = 0; i < tags.length; i++) {
      const tg = tags[i];
      const enter = i === 0 ? 1.0 : FK.prog(t, (i - 1) * 0.22, (i - 1) * 0.22 + 0.38, 'outBack');
      if (enter <= 0.01) continue;
      const litP = FK.prog(t, tg.litAt, tg.litAt + 0.32, 'outBack');
      const isLit = litP > 0.15;
      const tbob = Math.sin(t * 2.4 + i * 1.4) * 5;
      const pulse = isLit && t - tg.litAt < 0.35 ? 1 + 0.06 * Math.sin(((t - tg.litAt) / 0.35) * Math.PI) : 1;

      const col = isLit ? K.C.cobalt : K.C.bone;
      const tc = isLit ? K.C.white : K.C.ink;

      g.save();
      g.translate(268, tg.y + tbob);
      g.rotate(tg.rot);
      g.scale(enter * pulse, enter * pulse);
      K.card(g, 0, 0, 480, 114, col, { border: 12, r: 22 });
      K.txt(g, 'number field', -12, 24, 70, tc, { sh: false });
      g.restore();

      // Green check badge on top-right corner of the tag (clear of text)
      drawCheck(g, K, 512, tg.y - 52 + tbob, 28, litP);
    }

    // 6. "Artin" and "Dedekind" as two stamped chips (64 px) at the bottom
    const pArtin = FK.prog(t, 1.55, 2.02, 'outBack');
    if (pArtin > 0.01) {
      const abob = Math.sin(t * 2.6 + 0.5) * 5;
      K.tag(g, 'Artin', 300, 880 + abob, 280, 108, K.C.brass, 64, {
        border: 12, r: 20, rot: -0.04, sc: pArtin, tc: K.C.ink,
      });
    }

    const pDede = FK.prog(t, 1.85, 2.32, 'outBack');
    if (pDede > 0.01) {
      const dbob = Math.sin(t * 2.6 + 2.0) * 5;
      K.tag(g, 'Dedekind', 745, 880 + dbob, 390, 108, K.C.forest, 64, {
        border: 12, r: 20, rot: 0.032, sc: pDede, tc: K.C.white,
      });
    }
  };
})();
