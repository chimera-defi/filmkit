(() => { window.SCENES = window.SCENES || {};
  // s04 (9-12 s): Mock Lean code window (AbcInequalityRationals.lean), 3 whole lines ending in a green "checked" bar, + "posted 14 Dec" tag arrow.
  window.SCENES.s04 = function (g, t, K) {
    const { C, card, txt, tag, line, dot, arrow } = K;
    const pr = FK.prog, e3 = FK.ease.out3;

    const bob = Math.sin(t * 2.2) * 6;
    const wx = 540, wy = 410 + bob, ww = 930, wh = 590;
    const winSc = 0.96 + 0.04 * e3(pr(t, 0, 0.3));

    // Main dark ink window card
    card(g, wx, wy, ww, wh, C.ink, { sc: winSc, border: 16, r: 28 });

    g.save();
    g.translate(wx, wy);
    g.scale(winSc, winSc);

    // Title bar strip inside rounded window
    const topY = -wh / 2;
    const barH = 92;
    g.save();
    g.beginPath();
    g.roundRect(-ww / 2, topY, ww, wh, 28);
    g.clip();
    g.fillStyle = C.steel;
    g.fillRect(-ww / 2, topY, ww, barH);
    line(g, -ww / 2, topY + barH, ww / 2, topY + barH, 4, 'rgba(244,241,234,0.18)');
    g.restore();

    // Three traffic dots
    const dotY = topY + barH / 2;
    dot(g, -ww / 2 + 48, dotY, 15, C.coral, { sh: 0 });
    dot(g, -ww / 2 + 94, dotY, 15, C.mustard, { sh: 0 });
    dot(g, -ww / 2 + 140, dotY, 15, C.green, { sh: 0 });

    // Filename in title bar (mono, 40 px)
    txt(g, 'AbcInequalityRationals.lean', -ww / 2 + 188, dotY + 14, 40, C.chalk, {
      al: 'left',
      f: 'DejaVu Sans Mono, monospace',
      w: 700,
      sh: false,
    });

    // Line 1 (on screen at t=0, settles upward): c ≤ K · rad(abc)^(1 + 1/(n+1))
    const l1 = e3(pr(t, 0, 0.35));
    const l1Y = -102 + (1 - l1) * 26;
    const mono = 'DejaVu Sans Mono, monospace';
    txt(g, 'c ≤ K · rad(abc)', -ww / 2 + 52, l1Y, 54, C.white, { al: 'left', f: mono, w: 700, sh: false });
    // Raised superscript exponent: 1 + 1/(n+1)
    txt(g, '1 + 1/(n+1)', -ww / 2 + 586, l1Y - 30, 38, C.mustard, { al: 'left', f: mono, w: 700, sh: false });

    // Line 2 (slides up whole): := by
    const l2 = e3(pr(t, 0.30, 0.68));
    if (l2 > 0.01) {
      const l2Y = 10 + (1 - l2) * 34;
      txt(g, ':= by', -ww / 2 + 52, l2Y, 62, C.chalk, { al: 'left', f: mono, w: 700, a: l2, sh: false });
    }

    // Line 3: pulsing green highlight bar + huge "checked" (130 px) in ink
    const barU = pr(t, 0.78, 1.18, 'outBack');
    if (barU > 0.01) {
      const pulse = 1 + 0.03 * Math.sin(t * 7.5);
      const barW = 790 * Math.min(barU, 1.04) * pulse;
      const barH2 = 160;
      const barCY = 162;
      g.save();
      g.fillStyle = C.green;
      g.beginPath();
      g.roundRect(-barW / 2, barCY - barH2 / 2, barW, barH2, 20);
      g.fill();
      g.strokeStyle = C.forest;
      g.lineWidth = 6;
      g.stroke();
      g.restore();

      const sSc = pr(t, 0.92, 1.35, 'outBack');
      if (sSc > 0.01) {
        txt(g, 'checked', 0, barCY + 44, 130, C.ink, { f: mono, w: 900, sc: sSc, sh: false });
      }
    }

    g.restore();

    // Tag + arrow: "posted 14 Dec" (64 px) pointing up to checked
    const tagSc = pr(t, 1.44, 1.88, 'outBack');
    if (tagSc > 0.01) {
      const ty = 865 + Math.sin(t * 2.8 + 0.8) * 6;
      tag(g, 'posted 14 Dec', 605, ty, 520, 108, C.forest, 64, {
        sc: tagSc,
        rot: -2 * Math.PI / 180,
        border: 14,
        r: 22,
      });

      const arrU = e3(pr(t, 1.52, 1.92));
      if (arrU > 0.01) {
        const x0 = 315, y0 = ty - 28;
        const x1 = 385, y1 = wy + 228;
        arrow(g, x0, y0, FK.lerp(x0, x1, arrU), FK.lerp(y0, y1, arrU), 14, C.green, { a: arrU });
      }
    }
  };
})();
