// s15.js: Roth's exceptions would be findable (42-45 s)
// Card with cube root of 2 drawn as raised '3' + '√2' (150 px, no ∛ glyph),
// row of 5 fraction chips (3/2, 5/4, 63/50, 4/3, 7/5, mono 56 px), two tagged red "exceptions" (64 px),
// amber stamp "explicit threshold" (80 px) slamming in at 1.4 s + green tick, and "after it: none" (64 px).
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';
  const CREAM = '#f7f4ec';

  function drawGreenTick(g, K, cx, cy, sc) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(cx, cy);
    g.scale(sc, sc);

    // Hard shadow
    g.beginPath();
    g.arc(10, 14, 74, 0, K.TAU);
    g.fillStyle = 'rgba(0,0,0,0.48)';
    g.fill();

    // Cream border + green disc
    g.beginPath();
    g.arc(0, 0, 74, 0, K.TAU);
    g.fillStyle = CREAM;
    g.fill();
    g.beginPath();
    g.arc(0, 0, 62, 0, K.TAU);
    g.fillStyle = K.C.mustard;
    g.fill();

    // Crisp white checkmark
    g.strokeStyle = K.C.white;
    g.lineWidth = 18;
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.beginPath();
    g.moveTo(-28, 2);
    g.lineTo(-6, 24);
    g.lineTo(32, -22);
    g.stroke();

    g.restore();
  }

  window.SCENES.s15 = function (g, t, K) {
    const bob = Math.sin(t * 2.4) * 5;

    // Top-left card: cube root of 2 drawn as raised '3' + '√2' (150 px) — visible from t=0
    const crSc = FK.lerp(0.90, 1.0, FK.prog(t, 0.0, 0.42, 'outBack'));
    g.save();
    g.translate(230, 195 + bob);
    g.rotate(-0.025 + Math.sin(t * 1.9) * 0.008);
    g.scale(crSc, crSc);
    K.card(g, 0, 0, 310, 210, K.C.cobalt, { border: 14, r: 24 });
    // Raised small '3'
    K.txt(g, '3', -82, -20, 76, K.C.mustard, { f: MONO, sh: false });
    // '√2' at 150 px
    K.txt(g, '\u221A2', 26, 56, 150, K.C.white, { f: MONO, sh: false });
    g.restore();

    // Row of 5 fraction chips approximating cube root of 2 (mono 56 px)
    const chips = [
      { label: '3/2',   x: 132, w: 146, exc: false, t0: 0.12 },
      { label: '5/4',   x: 314, w: 146, exc: true,  t0: 0.28 },
      { label: '63/50', x: 496, w: 190, exc: true,  t0: 0.44 },
      { label: '4/3',   x: 678, w: 146, exc: false, t0: 0.60 },
      { label: '7/5',   x: 892, w: 146, exc: false, t0: 0.76 },
    ];
    const chipY = 468;

    // Top-right red tag "exceptions" (64 px) + crisp connectors to the 2 red chips
    const excP = FK.prog(t, 0.88, 1.32, 'outBack');
    if (excP > 0.01) {
      const exX = 720, exY = 195 - bob * 0.7;
      // Crisp connector lines to 4/3 and 5/4
      const lp = FK.prog(t, 0.96, 1.30, 'out3');
      if (lp > 0.01) {
        K.line(g, exX - 80, exY + 58, FK.lerp(exX - 80, 314, lp), FK.lerp(exY + 58, chipY - 72, lp), 8, K.C.coral, { dash: [14, 10] });
        K.line(g, exX - 20, exY + 58, FK.lerp(exX - 20, 496, lp), FK.lerp(exY + 58, chipY - 72, lp), 8, K.C.coral, { dash: [14, 10] });
      }
      K.tag(g, 'exceptions', exX, exY, 450, 114, K.C.oxblood, 64, {
        rot: 0.022 + Math.sin(t * 2.0 + 1) * 0.008, sc: excP, border: 14, r: 22, tc: K.C.white,
      });
    }

    // Draw the 5 fraction chips
    for (let i = 0; i < chips.length; i++) {
      const ch = chips[i];
      const p = FK.prog(t, ch.t0, ch.t0 + 0.36, 'outBack');
      if (p <= 0.01) continue;
      const cBob = Math.sin(t * 2.5 + i * 0.9) * 5;
      const highlight = ch.exc ? FK.prog(t, 0.82, 1.08, 'out3') : 0;
      const col = highlight > 0.5 ? K.C.oxblood : K.C.bone;
      const tc = highlight > 0.5 ? K.C.white : K.C.ink;
      K.tag(g, ch.label, ch.x, chipY + cBob, ch.w, 118, col, 56, {
        f: MONO, border: 10, r: 20, sc: p, tc, rot: (i % 2 ? 0.018 : -0.018),
      });
    }

    // Amber stamp "explicit threshold" (80 px) slams in at t=1.40 s
    const stP = FK.prog(t, 1.40, 1.78, 'outBack');
    if (stP > 0.01) {
      const slamSc = FK.lerp(1.45, 1.0, FK.prog(t, 1.40, 1.66, 'out3'));
      const alpha = FK.clamp((t - 1.40) / 0.12, 0, 1);
      K.tag(g, 'explicit threshold', 452, 725 + bob * 0.6, 774, 134, K.C.mustard, 70, {
        rot: -0.022 + Math.sin(t * 1.8 + 2) * 0.006, sc: slamSc, a: alpha, border: 14, r: 24, tc: K.C.ink,
      });
    }

    // Green tick pops in beside the stamp
    const tkP = FK.prog(t, 1.68, 2.08, 'outBack');
    drawGreenTick(g, K, 954, 725 + bob * 0.6, tkP);

    // Bottom text: "after it: none" (64 px)
    const afP = FK.prog(t, 1.88, 2.32, 'outBack');
    if (afP > 0.01) {
      K.tag(g, 'after it: none', 540, 912 - bob * 0.5, 560, 104, K.C.forest, 64, {
        rot: 0.012, sc: afP, border: 12, r: 22, tc: K.C.white,
      });
    }
  };
})();
