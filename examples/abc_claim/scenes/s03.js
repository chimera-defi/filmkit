(() => { window.SCENES = window.SCENES || {};
  // s03 (6-9 s): 41 small file tiles (7x5 + 6 = 41) pop in rapid wave order, then big "41" + "7,424 lines" card.
  window.SCENES.s03 = function (g, t, K) {
    const { C, card, txt, line } = K;
    const pr = FK.prog, ob = FK.ease.outBack, e3 = FK.ease.out3;

    const COLS = 7, TOTAL = 41;
    const tw = 104, th = 126;
    const dx = 132, dy = 150;
    const xStart = 144; // (144 + 6*132) = 936; center = 540
    const yStart = 128; // row 5 center = 878, bottom = 941

    // Draw one crisp file tile with folded top-right corner and tiny line pattern
    const drawFileTile = (x, y, sc, idx) => {
      if (sc <= 0.01) return;
      const hw = tw / 2, hh = th / 2, fold = 26;
      const rot = (FK.hash(idx, 11) - 0.5) * 0.05;
      g.save();
      g.translate(x, y);
      g.rotate(rot);
      g.scale(sc, sc);

      // Hard offset shadow
      g.fillStyle = 'rgba(0,0,0,0.45)';
      g.beginPath();
      g.moveTo(-hw + 8, -hh + 10);
      g.lineTo(hw - fold + 8, -hh + 10);
      g.lineTo(hw + 8, -hh + fold + 10);
      g.lineTo(hw + 8, hh + 10);
      g.lineTo(-hw + 8, hh + 10);
      g.closePath();
      g.fill();

      // Paper body
      g.fillStyle = idx % 5 === 0 ? C.chalk : C.bone;
      g.beginPath();
      g.moveTo(-hw, -hh);
      g.lineTo(hw - fold, -hh);
      g.lineTo(hw, -hh + fold);
      g.lineTo(hw, hh);
      g.lineTo(-hw, hh);
      g.closePath();
      g.fill();

      // Crisp border
      g.strokeStyle = C.ink;
      g.lineWidth = 3;
      g.stroke();

      // Folded corner flap
      g.fillStyle = '#c9c2b2';
      g.beginPath();
      g.moveTo(hw - fold, -hh);
      g.lineTo(hw - fold, -hh + fold);
      g.lineTo(hw, -hh + fold);
      g.closePath();
      g.fill();
      g.stroke();

      // Tiny code line pattern (3-4 crisp bars)
      const bars = [0.46, 0.72, 0.60, 0.38];
      bars.forEach((frac, b) => {
        const ly = -16 + b * 20;
        const w = (tw - 30) * frac;
        g.fillStyle = b === 0 ? C.cobalt : 'rgba(14,15,18,0.45)';
        g.fillRect(-hw + 15, ly, w, 6);
      });

      g.restore();
    };

    // Wave pop-in: first ~10 tiles already visible at t=0, all 41 done by 1.65 s
    for (let i = 0; i < TOTAL; i++) {
      const r = Math.floor(i / COLS);
      const c = i % COLS;
      const wave = c * 0.11 + r * 0.14; // max wave = 6*0.11 + 5*0.14 = 1.36
      const t0 = wave - 0.36; // first ~10 tiles already popped at t=0
      const u = pr(t, t0, t0 + 0.36, 'outBack');
      const sc = t0 < 0 ? Math.min(1.06, Math.max(0.88, u)) : u;
      const drift = Math.sin(t * 2.4 + i * 0.45) * 3;
      drawFileTile(xStart + c * dx, yStart + r * dy + drift, sc, i);
    }

    // Center summary card with big "41" (260 px, amber/mustard) and "7,424 lines" (80 px mono)
    const badgeSc = pr(t, 1.45, 1.95, 'outBack');
    if (badgeSc > 0.01) {
      const by = 515 + Math.sin(t * 2.5) * 7;
      card(g, 540, by, 680, 420, C.ink, { sc: badgeSc, border: 18, r: 30, rot: -1.5 * Math.PI / 180 });

      g.save();
      g.translate(540, by);
      g.rotate(-1.5 * Math.PI / 180);
      g.scale(badgeSc, badgeSc);

      // Count up rapidly 1 -> 41 as badge pops in, locked at 41 by 1.95 s
      const countU = e3(pr(t, 1.45, 1.92));
      const num = Math.max(1, Math.round(1 + 40 * countU));
      txt(g, String(num), 0, 56, 260, C.mustard, { sh: true });

      const subSc = pr(t, 1.78, 2.22, 'outBack');
      if (subSc > 0.01) {
        line(g, -250 * Math.min(subSc, 1), 98, 250 * Math.min(subSc, 1), 98, 5, C.orange);
        txt(g, '7,424 lines', 0, 174, 80, C.white, { f: 'DejaVu Sans Mono, monospace', sc: subSc, sh: false });
      }
      g.restore();
    }
  };
})();
