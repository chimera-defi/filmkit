// z03: one big key in the middle, eight locks on a ring pop open as lines reach them (5 s). CLAIMED tag.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, F = [C.sky, C.mustard, C.coral, C.green, C.violet, C.orange, C.cobalt, C.sky], CX = 540, CY = 470;
    for (let i = 0; i < 8; i++) { const a = -Math.PI / 2 + i * Math.PI / 4, x = CX + Math.cos(a) * 360, y = CY + Math.sin(a) * 300, lp = P(1.3 + i * .22, 1.7 + i * .22, 'out3');
      K.line(g, CX + Math.cos(a) * 130, CY + Math.sin(a) * 120, x - Math.cos(a) * 62, y - Math.sin(a) * 60, 6, C.ink, lp, 80 + i, { amp: 2, dash: [2, 16] });
      const open = i >= 6 ? 0 : P(1.7 + i * .22, 2 + i * .22, 'outBack'), sp = P(.05 + i * .06, .4 + i * .06, 'outBack'); if (sp <= .01) continue;
      g.save(); g.translate(x, y); g.scale(sp, sp);
      K.stroke(g, [[-20, -42], [-20, -78 - 14 * open], [0, -96 - 14 * open], [26, -78 - 14 * open], [26, open > .5 ? -62 : -42]], 12, C.ink, 1, 90 + i, { amp: 1.2 });
      K.note(g, 0, 0, 100, 84, open > .5 ? C.green : (i >= 6 ? C.grey : F[i]), { lw: 6, id: 100 + i }); g.restore(); }
    const kp = P(.2, .9, 'outBack'), kb = Math.sin(t * 2) * 5; g.save(); g.translate(CX, CY + kb); g.scale(kp, kp); g.rotate(-.12);
    K.blob(g, -70, 0, 74, C.mustard, { lw: 9, id: 110 }); K.blob(g, -70, 0, 26, C.paper, { lw: 6, id: 111 });
    K.line(g, 4, 0, 150, 0, 22, C.ink, 1, 112, { amp: 1 }); K.line(g, 4, 0, 150, 0, 10, C.mustard, 1, 113, { amp: 0 });
    [78, 114, 140].forEach((x, j) => K.line(g, x, 0, x, 40 - j * 8, 18, C.ink, 1, 114 + j, { amp: .8 })); g.restore();
    const k = P(.5, 1.1, 'outBack'); if (k > .01) K.tag(g, 'CLAIMED: a master key for one part', 540, 940, 900, 92, C.orange, 46, { sc: k, rot: -.01 });
  };
})();
