// s03.js: Beat 3 (100-door intuition) — 1/100 on yours, 99/100 on the other 99. Host opens 98 goat doors -> 99% vs 1%.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s03 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'out3') => FK.prog(t, a, b, e);

    // Header pill
    K.tag(g, 'NOW TRY 100 DOORS', 540, 96, 680, 76, C.cobalt, 44, { border: 7, r: 18, tc: C.white });

    // Machined plate behind 10x10 door grid
    K.note(g, 540, 466, 946, 566, C.slate, { border: 9, r: 22 });

    const sweep = P(1.5, 3.55, 'linear');
    const done = t >= 3.65;
    const SURVIVOR = 72; // Door #73 stays closed alongside Door #1

    const startX = 115, startY = 226, stepX = 85, stepY = 52;
    const tw = 70, th = 40;

    for (let i = 0; i < 100; i++) {
      const col = i % 10;
      const row = Math.floor(i / 10);
      const cx = startX + col * stepX;
      const cy = startY + row * stepY;

      let fill = C.mustard;
      let txtCol = C.dark;
      let label = String(i + 1);
      let isOpenGoat = false;

      if (i === 0) {
        fill = C.orange;
        txtCol = C.dark;
      } else if (i === SURVIVOR) {
        fill = done ? C.green : C.mustard;
        txtCol = C.dark;
      } else {
        // Deterministic cascade order for the 98 goat doors
        const order = (i * 37) % 100 / 100;
        if (sweep > order) {
          isOpenGoat = true;
          fill = C.recess;
        }
      }

      g.save();
      g.fillStyle = fill;
      g.beginPath(); g.roundRect(cx - tw / 2, cy - th / 2, tw, th, 7); g.fill();
      if (i === 0 || (i === SURVIVOR && done)) {
        g.strokeStyle = C.white;
        g.lineWidth = 4;
        g.stroke();
      }
      if (isOpenGoat) {
        g.strokeStyle = 'rgba(255,111,97,0.38)';
        g.lineWidth = 3;
        g.beginPath();
        g.moveTo(cx - 12, cy - 8); g.lineTo(cx + 12, cy + 8);
        g.moveTo(cx + 12, cy - 8); g.lineTo(cx - 12, cy + 8);
        g.stroke();
      } else {
        K.txt(g, label, cx, cy + 9, 24, txtCol, { w: 900 });
      }
      g.restore();
    }

    // Impact ring on survivor Door #73 when 98 doors finish opening
    if (t >= 3.65 && t < 4.4) {
      const rp = (t - 3.65) / 0.75;
      const sx = startX + (SURVIVOR % 10) * stepX;
      const sy = startY + Math.floor(SURVIVOR / 10) * stepY;
      g.save();
      g.strokeStyle = `rgba(47,179,109,${(1 - rp) * 0.95})`;
      g.lineWidth = 10 * (1 - rp) + 2;
      g.beginPath(); g.arc(sx, sy, 28 + rp * 90, 0, K.TAU); g.stroke();
      g.restore();
    }

    // Bottom live counter cards
    K.tag(g, 'YOURS: 1/100', 278, 876, 412, 114, C.orange, 44, { border: 9, r: 20 });

    const rFill = done ? C.green : C.mustard;
    const rText = done ? 'LAST DOOR: 99%' : 'OTHER 99: 99/100';
    const rPop = done ? 1 + 0.07 * (1 - P(3.65, 4.1, 'outBack')) : 1;
    K.tag(g, rText, 782, 876, 456, 114, rFill, 44, { sc: rPop, border: 9, r: 20 });
  };
})();
