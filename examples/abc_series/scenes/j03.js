// j03: two news cards, magnifier, empty paper slot.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.j03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C; const card = (x, y, s, id) => { g.save(); g.translate(x, y); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); K.txt(g, "3 + 125 = 128", 0, 16, 40, C.ink); g.restore(); }; card(190, 85, 1, 1 + 0); 
    [['MLQ.ai', 300, C.sky], ['i10X', 780, C.mustard]].forEach(([s, x, col], i) => { const q = P(.2 + i * .3, .7 + i * .3, 'outBack'); g.save(); g.translate(x, 330); g.rotate((i ? .03 : -.03)); g.scale(q, q);
      K.note(g, 0, 0, 400, 260, col, { lw: 7, id: 900 + i }); K.txt(g, s, 0, -50, 84, C.ink); [20, 60, 100].forEach((y, k) => K.line(g, -140, y, 140 - k * 40, y, 10, C.ink, 1, 910 + i * 5 + k, { amp: 1.5 })); g.restore(); });
    const sl = P(1.2, 1.8, 'out3'); g.save(); g.setLineDash([22, 16]); K.rect(g, 540, 760, 560, 320, 8, C.grey, sl, 920, { dash: [22, 16] }); g.restore();
    K.txt(g, 'paper', 440, 790, 84, C.grey, { a: P(1.6, 2.1, 'out3') });
    const m = P(2.2, 3, 'outBack'), bob = Math.sin(t * 2.5) * 6; g.save(); g.translate(700 + (1 - m) * 200, 740 + bob - (1 - m) * 100); g.scale(m, m);
    K.circ(g, 0, 0, 90, 14, C.ink, 1, 930); K.line(g, 64, 64, 160, 160, 24, C.ink, 1, 931, { amp: 1 }); K.txt(g, '?', 0, 36, 110, C.orange); g.restore();
  };
})();
