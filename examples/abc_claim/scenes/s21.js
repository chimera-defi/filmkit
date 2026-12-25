// s21.js: Some proofs would lose a condition (60-63 s)
// Header ribbon "unconditional" (100 px); three stacked index cards titled
// "Miller's test", "Shanks-Tonelli", "Buchmann" (72 px, ink). The first two need only
// Dirichlet L-functions, certified in November, so they carry a green "since November" tag.
// Buchmann still has a red sticky note "if GRH" (64 px mono) that peels off and flies away,
// leaving a green tick.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';
  const RED = '#c9332b';

  function drawGreenTick(g, K, cx, cy, sc) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(cx, cy);
    g.scale(sc, sc);
    K.dot(g, 0, 0, 48, K.C.green, { sh: 0 });
    K.line(g, -20, 3, -5, 18, 12, K.C.white);
    K.line(g, -5, 18, 22, -16, 12, K.C.white);
    g.restore();
  }

  window.SCENES.s21 = function (g, t, K) {
    // 1. Header ribbon "unconditional" (100 px) — visible at t=0, emphasizes once all 3 notes fly off
    const hdrIn = FK.lerp(0.92, 1.0, FK.prog(t, 0.0, 0.45, 'outBack'));
    const allDone = FK.prog(t, 1.95, 2.35, 'outBack');
    const hdrSc = hdrIn * (1 + 0.05 * Math.sin(allDone * Math.PI));
    const hdrBob = Math.sin(t * 2.3) * 4;
    const hdrCol = allDone > 0.3 ? K.C.green : K.C.forest;
    const hdrTc = allDone > 0.3 ? K.C.ink : K.C.white;

    K.tag(g, 'unconditional', 540, 148 + hdrBob, 860, 138, hdrCol, 100, {
      border: 14, r: 24, sc: hdrSc, tc: hdrTc,
    });

    // 2. Three stacked index cards (already on screen at t=0)
    const cards = [
      { title: "Miller's test", y: 375, rot: -0.018, sinceNov: true },
      { title: 'Shanks-Tonelli', y: 595, rot: 0.014, sinceNov: true },
      { title: 'Buchmann', y: 815, rot: -0.015, peelAt: 1.40 },
    ];

    for (let i = 0; i < cards.length; i++) {
      const c = cards[i];
      const bob = Math.sin(t * 2.4 + i * 1.2) * 5;
      const cy = c.y + bob;
      const cw = 944;
      const ch = 164;

      g.save();
      g.translate(540, cy);
      g.rotate(c.rot);

      // Index card body (bone)
      K.card(g, 0, 0, cw, ch, K.C.bone, { border: 14, r: 22 });

      // Crisp ruled index-card top stripe
      K.line(g, -cw / 2 + 28, -ch / 2 + 30, cw / 2 - 28, -ch / 2 + 30, 6, K.C.cobalt, { a: 0.45 });

      // Algorithm title (72 px, ink, left-aligned)
      K.txt(g, c.title, -cw / 2 + 36, 30, 72, K.C.ink, { al: 'left', sh: false });

      if (c.sinceNov) {
        // Permanent green tag: Dirichlet L-functions covered since the November proof
        K.card(g, 328, 8, 258, 104, K.C.green, { border: 10, r: 16 });
        K.txt(g, 'since', 328, 0, 40, K.C.ink, { sh: false });
        K.txt(g, 'November', 328, 40, 40, K.C.ink, { sh: false });
      } else {
        // Green tick on the right side of the card (revealed as sticky note peels off)
        const tickP = FK.prog(t, c.peelAt + 0.12, c.peelAt + 0.48, 'outBack');
        drawGreenTick(g, K, cw / 2 - 110, 10, tickP);
      }

      g.restore();

      if (!c.sinceNov) {
        // 3. Red sticky note "if GRH" (64 px mono) that peels off and flies away
        const noteX0 = 540 + (cw / 2 - 144);
        const noteY0 = cy + 8;
        const peelP = FK.prog(t, c.peelAt, c.peelAt + 0.65, 'inOut3');
        const liftP = FK.prog(t, c.peelAt - 0.12, c.peelAt + 0.10, 'out3');

        if (peelP < 0.99) {
          const flyX = noteX0 + 680 * peelP * peelP;
          const flyY = noteY0 - 240 * peelP - 18 * liftP;
          const flyRot = 0.06 + 0.14 * liftP + 0.95 * peelP;
          const flySc = 1 + 0.08 * liftP - 0.15 * peelP;
          const flyA = 1 - FK.prog(peelP, 0.72, 1.0, 'linear');

          g.save();
          g.globalAlpha = flyA;
          K.tag(g, 'if GRH', flyX, flyY, 258, 104, RED, 64, {
            border: 10, r: 16, rot: flyRot, sc: flySc, f: MONO, tc: K.C.white,
          });
          g.restore();
        }
      }
    }
  };
})();
