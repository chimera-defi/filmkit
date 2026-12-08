(() => { window.SCENES = window.SCENES || {};
  // s06 (15-18 s): 2, 9, 11 break into primes (2, 3 × 3 [second 3 struck], 11); distinct primes slide & fuse into big violet 66 + ring + "rad = 66".
  window.SCENES.s06 = function (g, t, K) {
    const { C, card, txt, tag, line, ring, arrow } = K;
    const pr = FK.prog, e3 = FK.ease.out3, io = FK.ease.inOut3;
    const VIOLET = '#7b5ea7';

    // Top row: three number tiles 2, 9, 11 (on screen at t=0, matching s05 palette)
    const topY = 126 + Math.sin(t * 2.2) * 4;
    const tops = [
      ['2', 200, C.orange, -0.04],
      ['9', 540, C.cobalt, 0.03],
      ['11', 880, C.mustard, -0.03],
    ];
    tops.forEach(([s, x, col, rot], i) => {
      const sc = 0.94 + 0.06 * e3(pr(t, i * 0.06, i * 0.06 + 0.3));
      card(g, x, topY, s.length > 1 ? 182 : 160, 140, col, { sc, rot, border: 14, r: 22 });
      txt(g, s, x, topY + 48 * sc, 130, K.ink(col), { sh: false, rot, sc });
    });

    // Connector arrows from top row down to prime factor row
    const arrU = e3(pr(t, 0.15, 0.5));
    if (arrU > 0.01) {
      [200, 540, 880].forEach((x) => {
        const y0 = 212, y1 = 212 + 52 * arrU;
        arrow(g, x, y0, x, y1, 9, C.chalk, { a: arrU * 0.9 });
      });
    }

    // Row 2: prime factor tiles (2 -> 2, 9 -> 3 × 3, 11 -> 11)
    const pY = 342;
    const p1Sc = pr(t, 0.25, 0.62, 'outBack');
    const p2Sc = pr(t, 0.38, 0.75, 'outBack');
    const p3Sc = pr(t, 0.50, 0.87, 'outBack');

    // Strike-out progress for the second "3"
    const strikeU = e3(pr(t, 0.82, 1.18));

    // Helper for small prime tile
    const primeCard = (s, x, y, col, sc, a = 1) => {
      if (sc <= 0.01 || a <= 0.01) return;
      card(g, x, y, s.length > 1 ? 148 : 116, 116, col, { sc, border: 11, r: 18, a });
      txt(g, s, x, y + 38 * sc, 104, K.ink(col), { sh: false, sc, a });
    };

    // Draw static/dimmed ghosts in Row 2 once primes start sliding down, plus the struck second "3"
    const slideU = io(pr(t, 1.22, 1.65));
    const fuseU = io(pr(t, 1.68, 2.02));
    const fuseFade = 1 - e3(pr(t, 1.88, 2.06));

    // Second "3" stays in Row 2, dims and gets struck through
    if (p2Sc > 0.01) {
      const dupAlpha = FK.lerp(1, 0.32, strikeU);
      // × between the two 3s (fades with strike)
      txt(g, '×', 540, pY + 32, 86, C.white, { sc: p2Sc, a: FK.lerp(1, 0.25, strikeU), sh: false });
      primeCard('3', 646, pY, C.cobalt, p2Sc, dupAlpha);
      if (strikeU > 0.01) {
        const r = 52 * strikeU;
        line(g, 646 - r, pY - r, 646 + r, pY + r, 14, C.coral);
        line(g, 646 + r, pY - r, 646 - r, pY + r, 14, C.coral);
      }
    }

    // Distinct primes: 2 (from x=200), first 3 (from x=434), 11 (from x=880)
    // Stage 1: sit in Row 2 (y=342). Stage 2 (slideU): slide to y=590 at x=310, 540, 770 with × signs.
    // Stage 3 (fuseU): converge to x=540, y=615 and fade into the big 66 stamp.
    const kept = [
      ['2', 200, 310, C.orange, p1Sc],
      ['3', 434, 540, C.cobalt, p2Sc],
      ['11', 880, 770, C.mustard, p3Sc],
    ];

    if (fuseFade > 0.01) {
      kept.forEach(([s, x0, xMid, col, sc]) => {
        if (sc <= 0.01) return;
        const x1 = FK.lerp(x0, xMid, slideU);
        const x = FK.lerp(x1, 540, fuseU);
        const y1 = FK.lerp(pY, 590, slideU);
        const y = FK.lerp(y1, 615, fuseU);
        primeCard(s, x, y, col, sc * (1 - 0.15 * fuseU), fuseFade);
      });

      // Multiplication signs appearing between the 3 sliding primes
      const mulA = e3(pr(t, 1.38, 1.62)) * (1 - e3(pr(t, 1.72, 1.92)));
      if (mulA > 0.01) {
        txt(g, '×', FK.lerp(425, 540, fuseU), 624, 96, C.white, { a: mulA });
        txt(g, '×', FK.lerp(655, 540, fuseU), 624, 96, C.white, { a: mulA });
      }
    }

    // Leave subtle dim reference copies of kept primes in Row 2 once they slide down so the factorization stays legible
    if (slideU > 0.05) {
      const refA = 0.28 * slideU;
      primeCard('2', 200, pY, C.orange, 1, refA);
      primeCard('3', 434, pY, C.cobalt, 1, refA);
      primeCard('11', 880, pY, C.mustard, 1, refA);
    }

    // Big violet "66" (240 px) stamped with a crisp ring
    const stampSc = pr(t, 1.90, 2.32, 'outBack');
    if (stampSc > 0.01) {
      const sy = 622 + Math.sin(t * 2.6) * 6;
      const rBadge = 166 * stampSc;
      const rot = -0.04 + Math.sin(t * 2.0) * 0.015;

      // Hard offset shadow
      g.save();
      g.fillStyle = 'rgba(0,0,0,0.5)';
      g.beginPath();
      g.arc(540 + 12, sy + 16, rBadge + 14, 0, K.TAU);
      g.fill();
      // Cream die-cut border
      g.fillStyle = '#f7f4ec';
      g.beginPath();
      g.arc(540, sy, rBadge + 14, 0, K.TAU);
      g.fill();
      // Violet fill
      g.fillStyle = VIOLET;
      g.beginPath();
      g.arc(540, sy, rBadge, 0, K.TAU);
      g.fill();
      g.restore();

      // Crisp outer ring
      const ringPulse = 1 + 0.022 * Math.sin(t * 4.5);
      ring(g, 540, sy, (rBadge + 26) * ringPulse, 8, C.mustard, Math.min(stampSc, 1));

      // Big 240 px "66"
      txt(g, '66', 540, sy + 84 * stampSc, 240, C.white, { sc: stampSc, rot });
    }

    // "rad = 66" label (70 px) cleanly below the stamp with breathing room above caption
    const radSc = pr(t, 2.15, 2.52, 'outBack');
    if (radSc > 0.01) {
      const ry = 906 + Math.sin(t * 2.6 + 1.0) * 4;
      tag(g, 'rad = 66', 540, ry, 420, 92, C.bone, 70, {
        sc: radSc,
        f: 'DejaVu Sans Mono, monospace',
        border: 12,
        r: 20,
      });
    }
  };
})();
