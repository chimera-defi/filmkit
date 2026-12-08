// s07.js: Claim: c stays near its primes (18-21 s)
// Horizontal bar chart: long forest bar `rad` (66), dashed ceiling `K · rad^(1+1/(n+1))`,
// short oxblood bar `c` (11) well under the ceiling, ghost bar trying to stretch past and bouncing back,
// and pill tag `power just above 1`.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';

  function drawBar(g, K, x0, y, w, h, col, label, val, valCol) {
    if (w <= 4) return;
    const cx = x0 + w / 2;
    K.card(g, cx, y, w, h, col, { border: 12, r: 18 });
    const tc = K.ink(col);
    if (w > 180) {
      K.txt(g, label, x0 + 28, y + 22, 60, tc, { al: 'left', f: MONO, sh: false });
      K.txt(g, val, x0 + w - 28, y + 28, 76, valCol || tc, { al: 'right', f: MONO, sh: false });
    } else {
      K.txt(g, val, cx, y + 26, 68, valCol || tc, { f: MONO, sh: false });
    }
  }

  window.SCENES.s07 = function (g, t, K) {
    const baseX = 116;
    const ceilX = 830;
    const radY = 390;
    const cY = 605;
    const barH = 132;

    // Formula card for the ceiling: K · rad^(1+1/(n+1))
    const pForm = FK.lerp(0.92, 1.0, FK.prog(t, 0.0, 0.45, 'outBack'));
    const formBob = Math.sin(t * 2.4) * 4;
    g.save();
    g.translate(648, 126 + formBob);
    g.scale(pForm, pForm);
    K.card(g, 0, 0, 620, 114, K.C.ink, { border: 12, r: 22 });
    // Base text: "K · rad"
    K.txt(g, 'K · rad', -266, 26, 56, K.C.white, { al: 'left', f: MONO, sh: false });
    // Raised superscript: "1+1/(n+1)"
    K.txt(g, '1+1/(n+1)', -16, -6, 38, K.C.mustard, { al: 'left', f: MONO, sh: false });
    g.restore();

    // Pointer line from formula card to ceiling line
    const pCeil = FK.lerp(0.55, 1.0, FK.prog(t, 0.0, 0.55, 'out3'));
    K.arrow(g, 830, 198 + formBob * 0.5, ceilX, 248, 8, K.C.mustard, { a: pCeil });

    // Dashed ceiling line
    const ceilBot = FK.lerp(360, 742, pCeil);
    K.line(g, ceilX, 264, ceilX, ceilBot, 10, K.C.mustard, { dash: [22, 16], cap: 'butt' });

    // Left baseline axis
    K.line(g, baseX - 18, 268, baseX - 18, 742, 10, K.C.bone);

    // Bar 1: rad = 66 (long forest bar, already visible at t=0 and finishes growing)
    const pRad = FK.lerp(0.52, 1.0, FK.prog(t, 0.0, 0.65, 'out3'));
    const radW = 605 * pRad;
    drawBar(g, K, baseX, radY, radW, barH, K.C.forest, 'rad', '66', K.C.mustard);

    // Bar 2: c = 11 (short oxblood bar, clearly much shorter than rad)
    const pC = FK.lerp(0.35, 1.0, FK.prog(t, 0.22, 0.78, 'outBack'));
    const cW = 248 * FK.clamp(pC, 0, 1.08);
    drawBar(g, K, baseX, cY, cW, barH, K.C.oxblood, 'c', '11', K.C.white);

    // Ghost bar extending from c: tries to stretch past ceiling and gets pushed back
    if (t >= 0.85) {
      let ghostEnd;
      if (t < 1.52) {
        const u = FK.prog(t, 0.85, 1.52, 'out3');
        ghostEnd = FK.lerp(baseX + 260, ceilX + 76, u);
      } else if (t < 2.02) {
        const u = FK.prog(t, 1.52, 2.02, 'outBack');
        ghostEnd = FK.lerp(ceilX + 76, ceilX - 24, u);
      } else {
        // Gentle nudge against the ceiling
        ghostEnd = ceilX - 24 + Math.sin((t - 2.02) * 5.2) * 10;
      }

      const gx0 = baseX + 262;
      const gw = Math.max(0, ghostEnd - gx0);
      if (gw > 10) {
        g.save();
        g.fillStyle = 'rgba(255, 111, 97, 0.24)';
        g.beginPath();
        g.roundRect(gx0, cY - barH / 2, gw, barH, 16);
        g.fill();
        g.strokeStyle = K.C.coral;
        g.lineWidth = 8;
        g.setLineDash([18, 12]);
        g.stroke();
        g.restore();

        // Small arrow inside ghost bar showing push/rebound
        if (gw > 120) {
          const pushing = t < 1.52;
          const ax0 = pushing ? gx0 + 40 : ghostEnd - 40;
          const ax1 = pushing ? ghostEnd - 40 : gx0 + 40;
          K.arrow(g, ax0, cY, ax1, cY, 8, K.C.coral, { a: 0.9 });
        }
      }

      // Crisp bounce ticks at ceiling on impact (1.42..2.05)
      if (t > 1.42 && t < 2.15) {
        const imp = 1 - Math.abs((t - 1.65) / 0.5);
        const a = FK.clamp(imp * 1.4, 0, 1);
        const spread = 24 + (1 - a) * 26;
        K.line(g, ceilX + 18, cY - 54, ceilX + 18 + spread, cY - 72, 9, K.C.orange, { a });
        K.line(g, ceilX + 22, cY, ceilX + 22 + spread, cY, 9, K.C.orange, { a });
        K.line(g, ceilX + 18, cY + 54, ceilX + 18 + spread, cY + 72, 9, K.C.orange, { a });
      }
    }

    // Pill tag: "power just above 1" (64 px)
    const pPill = FK.prog(t, 1.55, 2.12, 'outBack');
    if (pPill > 0.01) {
      const pillBob = Math.sin(t * 2.8) * 5;
      K.tag(g, 'power just above 1', 540, 886 + pillBob, 770, 110, K.C.mustard, 64, {
        border: 12, r: 55, sc: pPill, tc: K.C.ink,
      });
    }
  };
})();
