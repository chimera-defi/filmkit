// s24.js: Proofs posted; match still open. (66-71 s, 5 s long, done by 3.5 s)
// Status board of FOUR rows sliding in 0.3 s apart, each with a round state light
// (pulsing by size only, no glow); big card "CLAIM" (200 px, ink on bone, tilted -3 deg)
// slams in at 0.3 s on top.
(() => {
  window.SCENES = window.SCENES || {};
  const RED = '#e03e36';

  function drawLight(g, K, x, y, kind, pulse, sc) {
    if (sc <= 0.01) return;
    const r = 34 * pulse * sc;
    g.save();
    g.translate(x, y);
    if (kind === 'check') {
      K.dot(g, 0, 0, r, K.C.green, { sh: 0 });
      K.line(g, -r * 0.42, r * 0.05, -r * 0.08, r * 0.38, 8, K.C.white);
      K.line(g, -r * 0.08, r * 0.38, r * 0.45, -r * 0.32, 8, K.C.white);
    } else if (kind === 'dash') {
      K.dot(g, 0, 0, r, K.C.mustard, { sh: 0 });
      K.line(g, -r * 0.45, 0, r * 0.45, 0, 9, K.C.ink);
    } else if (kind === 'ring') {
      K.ring(g, 0, 0, r - 4, 10, RED, 1);
    }
    g.restore();
  }

  window.SCENES.s24 = function (g, t, K) {
    // 1. Status board of FOUR rows (cards sliding in 0.3 s apart; row 1 already entering at t=0)
    const rows = [
      { text: '24 Dec: proofs posted', kind: 'check', t0: 0.00, y: 420, col: K.C.forest, tc: K.C.white },
      { text: '14 Dec: computer check', kind: 'check', t0: 0.90, y: 570, col: K.C.steel, tc: K.C.bone },
      { text: 'statement match: open', kind: 'dash', t0: 1.20, y: 720, col: K.C.steel, tc: K.C.bone },
      { text: 'peer review: none found', kind: 'ring', t0: 1.50, y: 870, col: K.C.oxblood, tc: K.C.white },
    ];

    for (let i = 0; i < rows.length; i++) {
      const row = rows[i];
      const slideP = i === 0
        ? FK.lerp(0.95, 1.0, FK.prog(t, 0.0, 0.35, 'out3'))
        : FK.prog(t, row.t0, row.t0 + 0.42, 'out3');
      if (slideP <= 0.01) continue;

      const bob = Math.sin(t * 2.1 + i * 1.1) * 4;
      const rx = FK.lerp(-540, 540, slideP);
      const ry = row.y + bob;
      const cw = 972;
      const ch = 118;

      K.card(g, rx, ry, cw, ch, row.col, { border: 10, r: 20 });

      // State light pops in shortly after the row arrives, then pulses by size only
      const lightPop = FK.prog(t, row.t0 + 0.28, row.t0 + 0.62, 'outBack');
      const pulse = 1 + 0.10 * Math.sin(t * 3.4 + i * 1.3);
      drawLight(g, K, rx - cw / 2 + 64, ry, row.kind, pulse, lightPop);

      // Row text (56 px, left-aligned)
      K.txt(g, row.text, rx - cw / 2 + 124, ry + 20, 56, row.tc, { al: 'left', sh: false });
    }

    // 2. Big card "CLAIM" (200 px, ink on bone, tilted -3 deg) slams in at 0.3 s on top
    const slamP = FK.prog(t, 0.30, 0.68, 'outBack');
    if (slamP > 0.01) {
      const claimSc = FK.lerp(1.42, 1.0, slamP);
      const claimA = FK.clamp(slamP * 2.5, 0, 1);
      const claimBob = Math.sin(t * 1.9) * 5;
      const claimRot = (-3 * Math.PI) / 180 + Math.sin(t * 1.6) * 0.008;

      g.save();
      g.translate(540, 166 + claimBob);
      g.rotate(claimRot);
      g.scale(claimSc, claimSc);
      g.globalAlpha = claimA;
      K.card(g, 0, 0, 770, 214, K.C.bone, { border: 16, r: 26 });
      K.txt(g, 'CLAIM', 0, 72, 200, K.C.ink, { sh: false });
      g.restore();
    }
  };
})();
