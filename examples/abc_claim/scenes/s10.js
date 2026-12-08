// s10.js: Goldfeld: the top unsolved problem (27-30 s)
// Giant geometric open quote mark in amber/mustard, quote card with 4 centred lines (66 px)
// sliding in whole, attribution "Dorian Goldfeld, Columbia" (60 px teal/forest),
// and a crisp flat diagonal sheen sweep across the card.
(() => {
  window.SCENES = window.SCENES || {};

  // Crisp geometric double open-quote mark (avoids non-ASCII quote glyphs)
  function drawOpenQuote(g, K, x, y, sc, col) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(x, y);
    g.scale(sc, sc);

    const drawOne = (ox, sh) => {
      g.save();
      g.translate(ox + (sh ? 10 : 0), sh ? 14 : 0);
      g.fillStyle = sh ? 'rgba(0,0,0,0.48)' : col;
      // Circular bulb
      g.beginPath();
      g.arc(0, 36, 46, 0, K.TAU);
      g.fill();
      // Swept upper tail (crisp geometric curve)
      g.beginPath();
      g.moveTo(-46, 34);
      g.bezierCurveTo(-50, -34, -8, -82, 42, -92);
      g.lineTo(50, -56);
      g.bezierCurveTo(18, -48, 2, -24, 2, 10);
      g.closePath();
      g.fill();
      g.restore();
    };

    drawOne(-58, true);
    drawOne(58, true);
    drawOne(-58, false);
    drawOne(58, false);
    g.restore();
  }

  window.SCENES.s10 = function (g, t, K) {
    const cardX = 540, cardY = 486, cardW = 890, cardH = 510;
    const pCard = FK.lerp(0.93, 1.0, FK.prog(t, 0.0, 0.45, 'outBack'));
    const bob = Math.sin(t * 2.2) * 5;

    // Main quote card — already on screen at t=0
    g.save();
    g.translate(cardX, cardY + bob);
    g.scale(pCard, pCard);
    K.card(g, 0, 0, cardW, cardH, K.C.bone, { border: 16, r: 28 });

    // Crisp flat diagonal highlight sweep clipped inside the card (no blur)
    const sweepU = FK.prog(t, 0.4, 2.8, 'inOut3');
    const sx = FK.lerp(-cardW * 0.78, cardW * 0.78, sweepU);
    g.save();
    g.beginPath();
    g.roundRect(-cardW / 2, -cardH / 2, cardW, cardH, 28);
    g.clip();
    g.fillStyle = 'rgba(255, 255, 255, 0.28)';
    g.beginPath();
    g.moveTo(sx - 90, -cardH / 2);
    g.lineTo(sx + 60, -cardH / 2);
    g.lineTo(sx - 120, cardH / 2);
    g.lineTo(sx - 270, cardH / 2);
    g.closePath();
    g.fill();

    // 4 whole lines sliding in smoothly (66 px, centred)
    const lines = [
      { s: 'the most important', t0: 0.0, y: -116 },
      { s: 'unsolved problem', t0: 0.34, y: -22 },
      { s: 'in Diophantine', t0: 0.68, y: 72 },
      { s: 'analysis', t0: 1.02, y: 166 },
    ];
    for (let i = 0; i < lines.length; i++) {
      const ln = lines[i];
      const u = i === 0
        ? FK.lerp(0.65, 1.0, FK.prog(t, 0.0, 0.42, 'out3'))
        : FK.prog(t, ln.t0, ln.t0 + 0.46, 'out3');
      if (u <= 0.01) continue;
      const dx = (1 - u) * -90;
      K.txt(g, ln.s, dx, ln.y, 66, K.C.ink, { a: u, sh: false });
    }
    g.restore();

    // Accent bar on left edge inside quote card
    K.line(g, -cardW / 2 + 34, -172, -cardW / 2 + 34, 178, 12, K.C.orange);

    g.restore();

    // Giant amber/mustard open quote mark overlapping top-left corner
    const pQ = FK.lerp(0.75, 1.0, FK.prog(t, 0.0, 0.55, 'outBack'));
    const qBob = Math.sin(t * 2.5 + 0.8) * 6;
    drawOpenQuote(g, K, 186, 192 + qBob, 1.32 * pQ, K.C.mustard);

    // Attribution tag: "Dorian Goldfeld, Columbia" (60 px, forest/teal)
    const pAttr = FK.prog(t, 1.42, 1.98, 'outBack');
    if (pAttr > 0.01) {
      const aBob = Math.sin(t * 2.4 + 1.8) * 5;
      K.tag(g, 'Dorian Goldfeld, Columbia', 540, 868 + aBob, 890, 110, K.C.forest, 58, {
        border: 14, r: 22, sc: pAttr,
      });
    }
  };
})();
