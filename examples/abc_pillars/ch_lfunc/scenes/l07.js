// l07.js: The "Wobbly Stool" visual — conditional "IF ERH" theorems wobble until the ERH leg locks solid.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l07 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.dust(g, t, 42);

    // Floor line
    K.line(g, 110, 825, 970, 825, 10, C.grey, 1);

    // Wobble stops cleanly at t = 2.25 when the ERH wedge/leg locks into place
    const locked = t >= 2.25;
    const lockP = e3(cl((t - 1.75) / 0.5));
    const wobble = locked ? 0 : Math.sin(t * 7.5) * 0.075 * (1 - lockP * 0.7);

    // Stool + stacked conditional theorems rotating together around floor contact
    g.save();
    g.translate(540, 560);
    g.rotate(wobble);

    // Stool seat
    K.note(g, 0, -10, 620, 66, C.orange, { border: 10, r: 16 });
    K.txt(g, 'CONDITIONAL THEOREMS', 0, 5, 38, C.dark);

    // Left leg (solid)
    K.note(g, -220, 145, 58, 240, C.paper, { border: 8, r: 10 });
    // Center leg (solid)
    K.note(g, 0, 145, 58, 240, C.paper, { border: 8, r: 10 });
    // Right leg ("IF ERH" — short & wobbly until lockP slides the ERH block under it!)
    K.note(g, 220, 112, 58, 175, locked ? C.green : C.coral, { border: 8, r: 10 });

    // Stacked theorem boxes sitting on the stool
    K.tag(g, '"IF ERH HOLDS..."', 0, -140, 540, 118, locked ? C.green : C.mustard, 50, { border: 10 });
    K.tag(g, '100s OF NUMBER-THEORY RESULTS', 0, -290, 740, 106, C.cobalt, 38, { border: 10 });
    g.restore();

    // Sliding ERH keystone block filling the gap under the right leg
    const blockX = FK.lerp(940, 760, lockP);
    if (t > 1.45) {
      K.tag(g, 'ERH', blockX, 788, 136, 74, C.green, 38, { border: 7, r: 10 });
    }

    // Status stamp at bottom
    const pStamp = ob(cl((t - 2.45) / 0.35));
    if (pStamp > 0.01) {
      K.tag(g, 'IF MATCH HOLDS  →  UNCONDITIONAL', 540, 932, 820, 90, C.green, 40, { sc: pStamp, border: 9 });
    } else {
      K.txt(g, 'BALANCING ON AN UNPROVED ASSUMPTION', 540, 935, 36, C.coral);
    }
  };
})();
