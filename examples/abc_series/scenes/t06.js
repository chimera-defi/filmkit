// t06: Proofs "out soon," he says (3 s). Giant orange pen quote marks, 'out soon' on a white note with attribution, and an hourglass with moving mustard sand.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.0) * 4;
    const pop = P(0, .42, 'outBack');
    g.save(); g.translate(540, 290 + bob); g.rotate(-.012); g.scale(.92 + .08 * pop, .92 + .08 * pop);
    K.note(g, 0, 0, 780, 460, C.white, { lw: 8, id: 61 });
    K.txt(g, 'out', 0, -45, 230, C.ink, { a: Math.min(1, .85 + P(0, .35, 'out3')) });
    K.txt(g, 'soon', 0, 120, 230, C.ink, { a: Math.min(1, .85 + P(.1, .45, 'out3')) });
    K.txt(g, 'Levent Alpöge, Dec 7', 0, 198, 60, C.ink, { a: P(.45, .85, 'out3') });
    const q1 = P(.1, .65, 'out3'), q2 = P(.28, .85, 'out3');
    [-355, -268].forEach((qx, i) => {
      const qy = -215, pts = [
        [qx + 42, qy - 68], [qx + 4, qy - 32], [qx - 18, qy + 10], [qx - 12, qy + 52],
        [qx + 18, qy + 62], [qx + 40, qy + 38], [qx + 24, qy + 12], [qx - 6, qy + 20]
      ];
      K.stroke(g, pts, 22, C.orange, i ? q2 : q1, 64 + i, { amp: 2.4 });
    });
    g.restore();
    // Pen-drawn hourglass below with moving flat mustard sand
    const hp = P(.45, 1.05, 'out3'), sand = FK.lerp(.84, .14, P(.25, 2.95, 'linear'));
    const cx = 540, cy = 708, hw = 88, hh = 130;
    const topL = [[cx - hw, cy - hh], [cx - hw + 5, cy - 58], [cx - 13, cy - 8], [cx - 13, cy + 8], [cx - hw + 5, cy + 58], [cx - hw, cy + hh]];
    const topR = [[cx + hw, cy - hh], [cx + hw - 5, cy - 58], [cx + 13, cy - 8], [cx + 13, cy + 8], [cx + hw - 5, cy + 58], [cx + hw, cy + hh]];
    const sa = P(.6, .95, 'out3');
    if (sa > 0.01) {
      g.save(); g.globalAlpha *= sa; g.fillStyle = C.mustard;
      // Upper sand (clipped to upper funnel, slight riso offset)
      g.save(); g.beginPath(); g.moveTo(cx - hw + 6, cy - hh + 6); g.lineTo(cx + hw - 6, cy - hh + 6);
      g.lineTo(cx + hw - 8, cy - 58); g.lineTo(cx + 10, cy - 4); g.lineTo(cx - 10, cy - 4); g.lineTo(cx - hw + 8, cy - 58); g.closePath(); g.clip();
      const yTop = FK.lerp(cy - 10, cy - hh + 16, sand);
      g.fillRect(cx - hw, yTop + 3, hw * 2 + 6, (cy - yTop) + 4);
      g.restore();
      // Lower sand mound (clipped to lower funnel)
      g.save(); g.beginPath(); g.moveTo(cx - 10, cy + 4); g.lineTo(cx + 10, cy + 4);
      g.lineTo(cx + hw - 8, cy + 58); g.lineTo(cx + hw - 6, cy + hh - 4); g.lineTo(cx - hw + 6, cy + hh - 4); g.lineTo(cx - hw + 8, cy + 58); g.closePath(); g.clip();
      const fillH = FK.lerp(18, 108, 1 - sand), yBot = cy + hh - fillH;
      g.beginPath(); g.moveTo(cx - hw, cy + hh + 2); g.lineTo(cx - hw, yBot + 20); g.lineTo(cx + 4, yBot); g.lineTo(cx + hw + 6, yBot + 20); g.lineTo(cx + hw + 6, cy + hh + 2); g.closePath(); g.fill();
      g.restore();
      // Falling sand stream
      g.fillRect(cx - 3.5, cy - 2, 7, (cy + hh - fillH + 4) - (cy - 2));
      g.restore();
    }
    K.stroke(g, topL, 8, C.ink, hp, 70, { amp: 2 });
    K.stroke(g, topR, 8, C.ink, hp, 71, { amp: 2 });
    K.line(g, cx - hw - 20, cy - hh, cx + hw + 20, cy - hh, 11, C.ink, P(.4, .9, 'out3'), 72, { amp: 1.8 });
    K.line(g, cx - hw - 20, cy + hh, cx + hw + 20, cy + hh, 11, C.ink, P(.5, 1.0, 'out3'), 73, { amp: 1.8 });
    K.txt(g, 'no date given', 540, 935, 56, C.ink, { a: P(1.2, 1.65, 'out3') });
    K.line(g, 360, 956, 720, 956, 7, C.orange, P(1.85, 2.55, 'out3'), 74, { amp: 2.5 });
  };
})();
