// j08: hourglass beside tally with empty tick box.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.j08 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C; const card = (x, y, s, id) => { g.save(); g.translate(x, y); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); K.txt(g, "3 + 125 = 128", 0, 16, 40, C.ink); g.restore(); }; card(190, 85, 1, 1 + 0); 
    const hp = P(.1, .8, 'outBack'); g.save(); g.translate(260, 560); g.scale(hp, hp);
    const f = (t * .25) % 1; g.fillStyle = C.mustard; g.beginPath(); g.moveTo(-70, -150 + 130 * f); g.lineTo(70, -150 + 130 * f); g.lineTo(0, -20); g.closePath(); g.fill(); g.beginPath(); g.moveTo(-60 * f, 150); g.lineTo(60 * f, 150); g.lineTo(0, 150 - 120 * f); g.closePath(); g.fill();
    K.stroke(g, [[-100, -190], [100, -190], [-100, -190], [-100, -170], [-8, 0], [-100, 170], [-100, 190], [100, 190], [100, 170], [8, 0], [100, -170], [100, -190]], 14, C.ink, 1, 1401, { amp: 1.2 }); g.restore();
    K.txt(g, 'wait', 260, 850, 90, C.ink, { a: P(.8, 1.3, 'out3') });
    const n = P(1.2, 1.8, 'outBack'); g.save(); g.translate(740, 480); g.scale(n, n); K.note(g, 0, 0, 500, 330, C.white, { lw: 8, id: 1410 }); K.txt(g, 'peer review', 0, -80, 64, C.ink); K.txt(g, 'checks:', 0, 0, 70, C.ink); K.txt(g, 'none found', 0, 90, 68, C.oxblood); g.restore();
    const bx = P(2.2, 2.8, 'outBack'); if (bx > .01) { g.save(); g.translate(740, 790); g.scale(bx, bx); K.rect(g, 0, 0, 130, 130, 10, C.ink, 1, 1420); g.restore(); }
  };
})();
