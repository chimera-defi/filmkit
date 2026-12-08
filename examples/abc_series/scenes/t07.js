// t07: A mathematician: "most significant day". Large white quote note, highlighter sweep behind "most significant day", cobalt attribution tag, coral caveat tag.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    const nPop = P(0, .45, 'outBack');
    const lines = ['"This is the', 'single most', 'significant day', 'in the modern era', 'of number theory."'];
    const px = 66, lh = 84, baseY = -140;

    // Large white quote note (present from t=0)
    g.save();
    g.translate(540, 350 + bob);
    g.rotate(-.016);
    const nSc = .92 + .08 * nPop;
    g.scale(nSc, nSc);
    K.note(g, 0, 0, 900, 540, C.white, { lw: 8, id: 71 });

    // Measure exact positions of "most" (line 1) and "significant day" (line 2) for the highlighter sweep
    g.font = `900 ${px}px Inter, sans-serif`;
    const wLine1 = g.measureText(lines[1]).width;
    const wPre = g.measureText('single ').width;
    const wMost = g.measureText('most').width;
    const mostCx = -wLine1 / 2 + wPre + wMost / 2;
    const wLine2 = g.measureText(lines[2]).width;

    K.hl(g, mostCx, baseY + lh * 1 - 21, wMost + 22, 68, C.mustard, P(.45, .75, 'out3'), .9);
    K.hl(g, 0, baseY + lh * 2 - 21, wLine2 + 26, 68, C.mustard, P(.72, 1.3, 'out3'), .9);

    lines.forEach((s, i) => K.txt(g, s, 0, baseY + i * lh, px, C.ink));
    g.restore();

    // Cobalt attribution tag
    const aPop = P(1.15, 1.65, 'outBack');
    if (aPop > .01) {
      K.tag(g, 'Bartosz Naskręcki, Dec 7', 540, 735 - bob * .7, 870, 102, C.cobalt, 56, {
        rot: .014, sc: .8 + .2 * aPop, a: Math.min(1, aPop * 2.5), lw: 7, id: 72
      });
    }

    // Small coral tag
    const cPop = P(1.65, 2.15, 'outBack');
    if (cPop > .01) {
      K.tag(g, 'a reaction, not a check', 540, 875 + bob * .6, 750, 96, C.coral, 56, {
        rot: -.018, sc: .8 + .2 * cPop, a: Math.min(1, cPop * 2.5), lw: 7, id: 73
      });
    }

    // Pen underline under the coral tag to keep motion alive past 2.2 s
    K.line(g, 200, 946 + bob * .6, 880, 940 + bob * .6, 8, C.coral, P(2.15, 2.75, 'out3'), 74, { amp: 3 });
  };
})();
