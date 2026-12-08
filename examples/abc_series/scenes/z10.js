// z10: status board: statements posted, proofs promised, checked: not yet (5 s). Timestamp from the source page.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z10 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, p = P(0, .45, 'outBack');
    g.save(); g.translate(540, 470); g.rotate(-.01); g.scale(.92 + .08 * p, .92 + .08 * p);
    K.note(g, 0, 0, 900, 700, C.white, { lw: 8, id: 220 });
    g.fillStyle = C.mustard; g.fillRect(-446, -346, 892, 120); K.line(g, -448, -226, 448, -228, 7, C.ink, P(.1, .5, 'out3'), 221);
    K.txt(g, 'as of Dec 8, 2:05 a.m. Pacific', 0, -266, 46, C.ink);
    [['Claim stated', 'yes', C.green], ['Proofs', 'promised', C.mustard], ['Checked', 'not yet', C.coral]].forEach(([a, b, col], i) => {
      const y = -90 + i * 190, rp = P(.5 + i * .5, .9 + i * .5, 'outBack'); if (rp <= .01) return;
      g.save(); g.translate(0, y); g.scale(1, rp); g.globalAlpha *= rp; K.txt(g, a, -400, 20, 66, C.ink, { al: 'left' }); K.tag(g, b, 270, 0, 330, 100, col, 56, { id: 222 + i, rot: .01 }); g.restore();
      if (i < 2) K.line(g, -400, y + 98, 400, y + 96, 4, C.grey, P(.7 + i * .5, 1.1 + i * .5, 'out3'), 230 + i, { amp: 2, a: .55, one: true }); });
    g.restore();
    K.txt(g, 'Still a claim.', 540, 940, 70, C.ink, { a: P(2.6, 3.1, 'out3') });
  };
})();
