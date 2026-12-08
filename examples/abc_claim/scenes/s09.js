// s09.js: Claimed before. Still called open. (24-27 s)
// Calendar-style "2012" (200 px, red) + "Mochizuki" (70 px) / "Kyoto" on left-upper card,
// "2018" (200 px, blue) + "Scholze and Stix" (64 px) on right-lower card,
// crisp zig-zag crack through 2012 at 1.0-1.6 s, "STILL OPEN" (110 px, amber, tilted) slams on at 1.8 s.
(() => {
  window.SCENES = window.SCENES || {};

  function drawCalendarCard(g, K, cx, cy, w, h, headerCol, year, yearCol, rot, sc) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);
    g.scale(sc, sc);
    K.card(g, 0, 0, w, h, K.C.bone, { border: 14, r: 24 });
    // Top calendar header strip clipped inside card
    g.save();
    g.beginPath();
    g.roundRect(-w / 2, -h / 2, w, h, 24);
    g.clip();
    g.fillStyle = headerCol;
    g.fillRect(-w / 2, -h / 2, w, 66);
    g.restore();
    // Two calendar punch rings in header
    K.dot(g, -w * 0.28, -h / 2 + 33, 13, K.C.steel, { sh: 0 });
    K.dot(g, w * 0.28, -h / 2 + 33, 13, K.C.steel, { sh: 0 });
    // Big year numeral (200 px)
    K.txt(g, year, 0, 102, 200, yearCol, { sh: false });
    g.restore();
  }

  function drawCrack(g, K, cx, cy, rot, p) {
    if (p <= 0.01) return;
    // Zig-zag crack vertices in local coordinates of 2012 card
    const pts = [
      [78, -144],
      [42, -82],
      [88, -26],
      [18, 26],
      [54, 86],
      [-12, 144],
    ];
    const segs = pts.length - 1;
    const total = p * segs;
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);

    // Thick dark crack + crisp steel core
    const strokeCrack = (lw, col) => {
      g.beginPath();
      g.moveTo(pts[0][0], pts[0][1]);
      for (let i = 0; i < segs; i++) {
        const u = FK.clamp(total - i, 0, 1);
        if (u <= 0) break;
        const x = FK.lerp(pts[i][0], pts[i + 1][0], u);
        const y = FK.lerp(pts[i][1], pts[i + 1][1], u);
        g.lineTo(x, y);
      }
      g.strokeStyle = col;
      g.lineWidth = lw;
      g.lineCap = 'round';
      g.lineJoin = 'miter';
      g.stroke();
    };
    strokeCrack(22, K.C.ink);
    strokeCrack(8, K.C.steel);
    g.restore();
  }

  window.SCENES.s09 = function (g, t, K) {
    const bob1 = Math.sin(t * 2.4) * 5;
    const bob2 = Math.sin(t * 2.4 + 1.4) * 5;

    // 2012 card (left-upper) — already on screen at t=0
    const p2012 = FK.lerp(0.90, 1.0, FK.prog(t, 0.0, 0.42, 'outBack'));
    const crackP = FK.prog(t, 1.0, 1.6, 'out3');
    const splitTilt = crackP * 0.024;
    const c1x = 325, c1y = 200 + bob1;
    drawCalendarCard(g, K, c1x, c1y, 520, 272, K.C.oxblood, '2012', K.C.oxblood, -0.025 - splitTilt, p2012);
    drawCrack(g, K, c1x, c1y, -0.025 - splitTilt, crackP);

    // Mochizuki (70 px) + Kyoto tag under 2012 card
    const pMoch = FK.lerp(0.82, 1.0, FK.prog(t, 0.12, 0.52, 'outBack'));
    K.tag(g, 'Mochizuki', 268, 392 + bob1 * 0.7, 420, 92, K.C.oxblood, 70, {
      border: 10, r: 18, sc: pMoch, rot: -0.02,
    });
    K.tag(g, 'Kyoto', 596, 392 + bob1 * 0.7, 200, 86, K.C.ink, 56, {
      border: 10, r: 18, sc: pMoch, rot: 0.02,
    });

    // 2018 card (right-lower)
    const p2018 = FK.prog(t, 0.35, 0.85, 'outBack');
    const c2x = 755, c2y = 700 + bob2;
    drawCalendarCard(g, K, c2x, c2y, 520, 272, K.C.cobalt, '2018', K.C.cobalt, 0.025, p2018);

    // Scholze and Stix (64 px) under 2018 card
    const pSS = FK.prog(t, 0.58, 1.05, 'outBack');
    if (pSS > 0.01) {
      K.tag(g, 'Scholze and Stix', 725, 898 + bob2 * 0.7, 610, 94, K.C.cobalt, 64, {
        border: 10, r: 18, sc: pSS, rot: 0.015,
      });
    }

    // Rubber stamp "STILL OPEN" (110 px, amber/mustard, tilted) slams on at 1.8 s with squash
    if (t >= 1.78) {
      const u = FK.clamp((t - 1.78) / 0.32, 0, 1);
      // Slam down from big scale (1.65 -> 1.0) with brief impact squash
      const sc = FK.lerp(1.68, 1.0, FK.ease.outBack(u));
      const impact = Math.sin(u * Math.PI) * (1 - u * 0.5);
      const sx = 1 + 0.12 * impact;
      const sy = 1 - 0.10 * impact;
      const stBob = t > 2.1 ? Math.sin((t - 2.1) * 3.0) * 4 : 0;

      g.save();
      g.translate(540, 540 + stBob);
      g.rotate(-0.08);
      g.scale(sc * sx, sc * sy);

      // Stamp outer plate + double crisp inner border
      K.card(g, 0, 0, 740, 152, K.C.ink, { border: 12, bc: K.C.mustard, r: 22 });
      g.strokeStyle = K.C.mustard;
      g.lineWidth = 8;
      g.beginPath();
      g.roundRect(-348, -56, 696, 112, 12);
      g.stroke();

      K.txt(g, 'STILL OPEN', 0, 38, 110, K.C.mustard, { sh: false });
      g.restore();
    }
  };
})();
