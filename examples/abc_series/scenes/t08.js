// t08: Claimed before. Still open. Horizontal pen timeline (2012, 2018, 2026) with alternating notes and a pen underline under "proof" drawn last.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t08 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const Y = 575, X1 = 180, X2 = 540, X3 = 900;
    const bob1 = Math.sin(t * 2.1) * 3.5, bob2 = Math.sin(t * 2.1 + 2) * 3.5, bob3 = Math.sin(t * 2.1 + 4) * 3.5;

    // Horizontal pen timeline drawn on from the left (already started at t=0)
    K.arrow(g, 70, Y, 1010, Y, 9, C.ink, .14 + .86 * P(0, 1.45, 'out3'), 80, { amp: 3 });

    // --- 2012: dot, year, connector, note above ---
    const p1 = P(0, .5, 'outBack'), a1 = .88 + .12 * P(0, .25, 'out3');
    K.line(g, X1, Y - 24, X1, 228 + bob1, 6, C.ink, .35 + .65 * P(0, .4, 'out3'), 81, { amp: 2 });
    K.blob(g, X1, Y, 22 * (.8 + .2 * p1), C.mustard, { lw: 6, id: 82, a: a1 });
    K.txt(g, '2012', X1, Y + 76, 60, C.ink, { a: a1 });

    g.save();
    g.translate(385, 138 + bob1);
    g.rotate(-.015);
    const sc1 = .92 + .08 * p1;
    g.scale(sc1, sc1);
    g.globalAlpha = a1;
    K.note(g, 0, 0, 680, 176, C.white, { lw: 7, id: 83 });
    K.txt(g, 'Mochizuki (Kyoto):', 0, -14, 56, C.ink);
    K.txt(g, 'claims a proof', 0, 54, 56, C.ink);

    // Measure "proof" in "claims a proof" so the cross-out lands right on it (drawn last)
    const xPop = P(1.9, 2.55, 'inOut3');
    if (xPop > .001) {
      g.font = '900 56px Inter, sans-serif';
      const wAll = g.measureText('claims a proof').width;
      const wPre = g.measureText('claims a ').width;
      const wProof = g.measureText('proof').width;
      const proofCx = -wAll / 2 + wPre + wProof / 2;
      K.line(g, proofCx - wProof / 2, 66, proofCx + wProof / 2, 68, 8, C.coral, xPop, 89, { amp: 2 });
    }
    g.restore();

    // --- 2018: dot, year, connector, note below ---
    const p2 = P(.55, 1.05, 'outBack');
    if (p2 > .01) {
      const a2 = Math.min(1, p2 * 2.5);
      K.line(g, X2, Y + 24, X2, 728 + bob2, 6, C.ink, P(.55, .9, 'out3'), 84, { amp: 2 });
      K.blob(g, X2, Y, 22 * p2, C.coral, { lw: 6, id: 85, a: a2 });
      K.txt(g, '2018', X2, Y - 40, 60, C.ink, { a: a2 });

      g.save();
      g.translate(540, 850 + bob2);
      g.rotate(.014);
      const sc2 = .85 + .15 * p2;
      g.scale(sc2, sc2);
      g.globalAlpha = a2;
      K.note(g, 0, 0, 770, 250, C.coral, { lw: 7, id: 86 });
      K.txt(g, 'Scholze and Stix:', 0, -48, 56, C.ink);
      K.txt(g, 'gap too severe for', 0, 20, 56, C.ink);
      K.txt(g, 'small fixes', 0, 88, 56, C.ink);
      g.restore();
    }

    // --- 2026: dot, year, connector, note above-right ---
    const p3 = P(1.15, 1.65, 'outBack');
    if (p3 > .01) {
      const a3 = Math.min(1, p3 * 2.5);
      K.line(g, X3, Y - 24, X3, 456 + bob3, 6, C.ink, P(1.15, 1.5, 'out3'), 87, { amp: 2 });
      K.blob(g, X3, Y, 22 * p3, C.sky, { lw: 6, id: 88, a: a3 });
      K.txt(g, '2026', X3, Y + 76, 60, C.ink, { a: a3 });

      g.save();
      g.translate(695, 366 + bob3);
      g.rotate(-.012);
      const sc3 = .85 + .15 * p3;
      g.scale(sc3, sc3);
      g.globalAlpha = a3;
      K.note(g, 0, 0, 660, 176, C.sky, { lw: 7, id: 91 });
      K.txt(g, 'abc still treated', 0, -14, 56, C.ink);
      K.txt(g, 'as open by most', 0, 54, 56, C.ink);
      g.restore();
    }
  };
})();
