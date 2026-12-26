// t09: Proofs posted 14 Dec, Lean checks each step (3 s). Five step boxes 1..5 joined by pen arrows; marker highlight bar sweeps across, turning each box from white to sky.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t09 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    const popTop = P(0, .38, 'outBack');
    // Top white tag: 'Lean: a computer checks every step' (2 lines, 64 px)
    g.save(); g.translate(540, 200 + bob); g.rotate(-.016); g.scale(.92 + .08 * popTop, .92 + .08 * popTop);
    K.note(g, 0, 0, 880, 224, C.white, { lw: 8, id: 901 });
    K.txt(g, 'Lean: a computer', 0, -8, 64, C.ink);
    K.txt(g, 'checks every step', 0, 68, 64, C.ink);
    g.restore();

    // Coral tag: 'Proofs posted 14 Dec'
    const popCoral = P(.12, .52, 'outBack');
    g.save(); g.translate(540, 432 - bob * .7); g.rotate(.018); g.scale(.88 + .12 * popCoral, .88 + .12 * popCoral); g.globalAlpha = Math.min(1, .8 + popCoral * .4);
    K.note(g, 0, 0, 830, 124, C.coral, { lw: 7, id: 902 });
    K.txt(g, 'Proofs posted 14 Dec', 0, 20, 58, C.ink);
    K.line(g, -355, 42, 355, 40, 8, C.ink, P(2.15, 2.75, 'out3'), 903, { amp: 2.5 });
    g.restore();

    // Row of 5 step boxes (1..5 in mono) joined by pen arrows
    const N = 5, BW = 122, BH = 148, STEP = 198, ROW_Y = 745;
    const xs = Array.from({ length: N }, (_, i) => 540 + (i - 2) * STEP);
    const sweep = P(.55, 2.15, 'inOut3');
    const barX = FK.lerp(56, 1024, sweep);

    // Subtle horizontal track highlight behind the boxes as the checker passes
    if (sweep > .01) {
      const hg = g.createLinearGradient(0, 0, 940, 0); hg.addColorStop(0, C.mustard); hg.addColorStop(1, C.mustard);
      g.save(); g.globalAlpha *= sweep * .28 * .55; g.fillStyle = hg; g.fillRect(70, ROW_Y - 105, 940 * sweep, 210); g.restore();
    }
    const barAlpha = P(.48, .62, 'out3') * (1 - P(2.1, 2.38, 'out3'));
    if (barAlpha > .01) K.line(g, barX, ROW_Y - 128, barX, ROW_Y + 128, 6, C.cobalt, 1, 950, { a: barAlpha * .85, amp: 2 });

    for (let i = 0; i < N; i++) {
      const bx = xs[i], by = ROW_Y + Math.sin(t * 2.2 + i * .7) * 3.5;
      const boxPop = P(i * .04, .32 + i * .04, 'outBack');
      // Fraction of this box swept by the bar (0..1)
      const fillFrac = sweep <= 0 ? 0 : FK.clamp((barX - (bx - BW / 2)) / BW, 0, 1);
      const bump = fillFrac > 0 && fillFrac < 1 ? Math.sin(fillFrac * Math.PI) * .07 : 0;

      g.save(); g.translate(bx, by); g.rotate((FK.hash(i, 91) - .5) * .05); g.scale((.92 + .08 * boxPop) * (1 + bump), (.92 + .08 * boxPop) * (1 + bump));
      // Offset riso fill: white base, wiping to sky as the checker bar passes over
      const ox = 8, oy = 6.5;
      g.fillStyle = C.white; g.beginPath(); g.roundRect(-BW / 2 + ox, -BH / 2 + oy, BW, BH, 12); g.fill();
      if (fillFrac > 0) {
        g.save(); g.beginPath(); g.roundRect(-BW / 2 + ox, -BH / 2 + oy, BW, BH, 12); g.clip();
        g.fillStyle = C.sky; g.fillRect(-BW / 2 + ox, -BH / 2 + oy, BW * fillFrac, BH);
        g.restore();
      }
      K.rect(g, 0, 0, BW, BH, 7, C.ink, 1, 910 + i);
      K.txt(g, String(i + 1), 0, 26, 76, C.ink, { f: 'DejaVu Sans Mono, monospace' });
      g.restore();

      // Pen arrow to next box
      if (i < N - 1) {
        const ap = P(.18 + i * .1, .52 + i * .1, 'out3');
        K.arrow(g, bx + BW / 2 + 8, ROW_Y, xs[i + 1] - BW / 2 - 10, ROW_Y, 6, C.ink, ap, 930 + i * 3, { amp: 1.5 });
      }
    }

    // Moving marker highlight bar sweeping across the boxes one by one
    if (barAlpha > .01) {
      g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = barAlpha * .72;
      g.fillStyle = C.mustard; g.fillRect(barX - 58, ROW_Y - 122, 116, 244);
      g.restore();
    }
  };
})();
