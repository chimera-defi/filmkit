// w11: master key with the 128 bar-and-band emblem slides across locks that click open.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w11 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, kx = 150 + 540 * P(.7, 2.3, 'inOut3');
    for (let i = 0; i < 3; i++) { const x = 240 + i * 300, open = P(.9 + i * .55, 1.2 + i * .55, 'outBack'), y = 780;
      K.stroke(g, [[x - 40, y - 40], [x - 40, y - 110 - 22 * open], [x, y - 134 - 22 * open], [x + 40, y - 110 - 22 * open], [x + 40, open > .5 ? y - 80 : y - 40]], 14, C.ink, 1, 960 + i, { amp: 1 });
      K.note(g, x, y, 190, 150, open > .5 ? C.green : C.grey, { lw: 8, id: 964 + i }); if (open > .5) K.check(g, x, y + 8, 40, 14, C.ink, open, 968 + i); }
    const kp = P(0, .5, 'outBack'), kb = Math.sin(t * 2.4) * 5; g.save(); g.translate(kx, 400 + kb); g.scale(kp, kp); g.rotate(-.1);
    K.blob(g, 0, 0, 120, C.mustard, { lw: 10, id: 970 }); K.blob(g, 0, 0, 90, C.paper, { lw: 5, id: 971 });
    g.fillStyle = C.coral; g.fillRect(-58, -62, 36, 116); K.rect(g, -40, -4, 36, 116, 5, C.ink, 1, 972, { amp: 1 }); g.fillStyle = C.sky; g.fillRect(-4, 14, 36, 36); K.rect(g, 14, 32, 36, 36, 5, C.ink, 1, 973, { amp: 1 });
    K.line(g, -68, -56, 68, -56, 6, C.ink, 1, 974, { amp: 1, dash: [10, 8] });
    K.line(g, 120, 0, 340, 0, 30, C.ink, 1, 975, { amp: 1 }); K.line(g, 120, 0, 340, 0, 16, C.mustard, 1, 976, { amp: 0 });
    [230, 290, 332].forEach((x, j) => K.line(g, x, 0, x, 50 - j * 8, 22, C.ink, 1, 977 + j, { amp: .8 })); g.restore();
    const w = P(.3, .9, 'outBack'); if (w > .01) K.tag(g, 'WOULD', 540, 900, 380, 100, C.orange, 66, { sc: w, rot: -.03, id: 985 });
  };
})();
