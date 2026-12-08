// h03: a two-hole outline with dots; 'size limit' box around the dots (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.h03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const o = [[190,560],[190,430],[300,330],[460,350],[540,430],[620,350],[780,330],[890,430],[890,560],[790,680],[620,690],[540,610],[460,690],[290,680],[190,560]];
    g.save(); g.globalAlpha *= P(0, .9, 'out3'); g.fillStyle = C.sky; g.beginPath(); o.forEach(([x, y], i) => i ? g.lineTo(x + 8, y + 7) : g.moveTo(x + 8, y + 7)); g.fill(); g.restore();
    K.stroke(g, o, 9, C.ink, P(0, 1.3, 'out3'), 550, { amp: 2 });
    [[385, 520], [695, 520]].forEach(([x, y], i) => { const p = P(.8 + i * .2, 1.4 + i * .2, 'outBack'); if (p > .01) { g.fillStyle = C.paper; g.beginPath(); g.ellipse(x, y, 62 * p, 52 * p, 0, 0, K.TAU); g.fill(); K.circ(g, x, y, 62 * p, 8, C.ink, 1, 551 + i, { rx: 1.1 }); } });
    [[200,500],[330,640],[540,370],[890,480],[740,336],[450,688]].forEach(([x, y], i) => { const p = P(1.5 + i * .18, 1.9 + i * .18, 'outBack'); if (p > .01) K.blob(g, x, y, 18 * p, C.orange, { lw: 5, id: 560 + i }); });
    K.txt(g, 'known: finitely many', 540, 190, 70, C.ink, { a: P(1.2, 1.8, 'out3') });
    const r = P(3, 4, 'out3'); K.rect(g, 540, 520, 860, 460, 9, C.coral, r, 570, { amp: 3 });
    const k = P(3.6, 4.2, 'outBack'); if (k > .01) K.tag(g, 'size limit', 540, 850, 520, 110, C.coral, 64, { sc: k, rot: -.02 });
  };
})();
