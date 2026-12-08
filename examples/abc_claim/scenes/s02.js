(() => { window.SCENES = window.SCENES || {};
  // s02 (3-6 s): Dec 7 announcement card — Levent Alpöge / Anthropic / "heavily heavily using Claude" + spark + date chip.
  window.SCENES.s02 = function (g, t, K) {
    const { C, card, txt, tag, line, dot, ring } = K;
    const pr = FK.prog, ob = FK.ease.outBack, e3 = FK.ease.out3;

    // Gentle continuous drift after initial settle
    const bob = Math.sin(t * 2.2) * 7;
    const cardSc = 0.94 + 0.06 * e3(pr(t, 0, 0.35));
    const cx = 540, cy = 565 + bob;
    const rot = 3 * Math.PI / 180;
    const cw = 840, ch = 500;

    // Speech-bubble tail (flat die-cut, matches card border + hard shadow)
    const drawTail = () => {
      const b = 18;
      g.save();
      g.translate(cx, cy);
      g.rotate(rot);
      g.scale(cardSc, cardSc);
      // Tail points down-left from bottom of card
      const tx0 = -150, tx1 = -40, tipX = -215, ty0 = ch / 2 - 4, tipY = ch / 2 + 105;
      // Hard shadow
      g.fillStyle = 'rgba(0,0,0,.5)';
      g.beginPath();
      g.moveTo(tx0 - b + 12, ty0 + 16);
      g.lineTo(tx1 + b + 12, ty0 + 16);
      g.lineTo(tipX + 12, tipY + b + 16);
      g.closePath();
      g.fill();
      // Cream border
      g.fillStyle = '#f7f4ec';
      g.beginPath();
      g.moveTo(tx0 - b, ty0);
      g.lineTo(tx1 + b, ty0);
      g.lineTo(tipX - 6, tipY + b);
      g.closePath();
      g.fill();
      // Fill
      g.fillStyle = C.cobalt;
      g.beginPath();
      g.moveTo(tx0 + 6, ty0 - 6);
      g.lineTo(tx1 - 6, ty0 - 6);
      g.lineTo(tipX + 12, tipY - 8);
      g.closePath();
      g.fill();
      g.restore();
    };

    drawTail();
    card(g, cx, cy, cw, ch, C.cobalt, { rot, sc: cardSc, border: 18, r: 32 });

    // Seamless cobalt bridge over the bottom border into the speech-bubble tail
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);
    g.scale(cardSc, cardSc);
    g.fillStyle = C.cobalt;
    g.beginPath();
    g.moveTo(-144, ch / 2 - 22);
    g.lineTo(-46, ch / 2 - 22);
    g.lineTo(-203, ch / 2 + 97);
    g.closePath();
    g.fill();
    g.restore();

    // Inside the announcement card (transform into card space)
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);
    g.scale(cardSc, cardSc);

    // Name: "Levent Alpöge" 78 px (on screen at t=0)
    txt(g, 'Levent Alpöge', 0, -142, 78, C.white, { sh: true });

    // "Anthropic" teal/forest tag directly beneath name
    const tagU = 0.85 + 0.15 * ob(pr(t, 0.05, 0.45));
    tag(g, 'Anthropic', 0, -56, 350, 78, C.forest, 56, { sc: tagU, border: 10, r: 18, sh: 0 });

    // Divider line
    const divU = e3(pr(t, 0.2, 0.6));
    if (divU > 0.01) {
      line(g, -330 * divU, 14, 330 * divU, 14, 5, 'rgba(244,241,234,0.35)');
    }

    // Big 2-line quote: "heavily heavily" / "using Claude"
    const q1 = pr(t, 0.45, 0.85, 'outBack');
    const q2 = pr(t, 0.72, 1.12, 'outBack');
    if (q1 > 0.01) {
      const yOff = (1 - Math.min(q1, 1)) * 28;
      txt(g, '"heavily heavily', 0, 108 + yOff, 72, C.mustard, { sc: Math.max(0.01, q1), it: true });
    }
    if (q2 > 0.01) {
      const yOff = (1 - Math.min(q2, 1)) * 28;
      txt(g, 'using Claude"', 0, 194 + yOff, 72, C.mustard, { sc: Math.max(0.01, q2), it: true });
    }
    g.restore();

    // Date chip "Dec 7, 2026" at top-left
    const dSc = pr(t, 0.12, 0.52, 'outBack');
    if (dSc > 0.01) {
      const dx = 285, dy = 160 + Math.sin(t * 2.2 + 1.2) * 5;
      tag(g, 'Dec 7, 2026', dx, dy, 410, 96, C.mustard, 58, { rot: -4 * Math.PI / 180, sc: dSc, border: 14, r: 22 });
    }

    // Small amber/orange spark dot that bobs and shoots 3 crisp spark strokes
    const spSc = pr(t, 0.9, 1.35, 'outBack');
    if (spSc > 0.01) {
      const sx = 900, sy = 250 + Math.sin(t * 4.4) * 11;
      const rDot = 40 * spSc;
      // Cream ring behind dot for die-cut pop
      dot(g, sx, sy, rDot + 10, '#f7f4ec', { sh: 1 });
      dot(g, sx, sy, rDot, C.orange, { sh: 0 });
      ring(g, sx, sy, rDot + 20 + Math.sin(t * 5) * 4, 5, C.mustard, 0.85 * Math.min(spSc, 1));

      // 3 crisp spark strokes shooting outward (top-right, up, right)
      const strokeU = pr(t, 1.15, 1.55, 'out3');
      if (strokeU > 0.01) {
        const pulse = 0.72 + 0.28 * Math.sin(t * 6.0);
        const angles = [-Math.PI * 0.62, -Math.PI * 0.34, -Math.PI * 0.06];
        angles.forEach((ang, idx) => {
          const p = 0.75 + 0.25 * Math.sin(t * 6.0 + idx * 0.9);
          const r0 = rDot + 28;
          const r1 = r0 + (48 + (idx === 1 ? 18 : 0)) * strokeU * p * pulse;
          line(
            g,
            sx + Math.cos(ang) * r0,
            sy + Math.sin(ang) * r0,
            sx + Math.cos(ang) * r1,
            sy + Math.sin(ang) * r1,
            12,
            idx === 1 ? C.orange : C.mustard
          );
        });
      }
    }
  };
})();
