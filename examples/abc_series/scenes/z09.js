// z09: a 3x3 puzzle with one gap; a piece marked "a bound" slides in (5 s). Missing for most of a century; claimed.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z09 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, F = [C.sky, C.mustard, C.coral, C.green, C.violet, C.orange, C.cobalt, C.sky, C.mustard], S = 230, X0 = 540 - S, Y0 = 380 - S;
    for (let i = 0; i < 9; i++) { if (i == 4) continue; const p = P(.1 + i * .1, .5 + i * .1, 'outBack'); if (p <= .01) continue; g.save(); g.translate(X0 + (i % 3) * S, Y0 + Math.floor(i / 3) * S); g.scale(p, p); K.note(g, 0, 0, S - 14, S - 14, F[i], { lw: 7, id: 200 + i, off: 7 }); g.restore(); }
    K.rect(g, 540, 380, S - 14, S - 14, 6, C.grey, P(.6, 1.2, 'out3'), 210, { dash: [14, 14] });
    const sl = P(2.2, 3, 'outBack'), px = 540 + 560 * (1 - sl), py = 380 - 20 * Math.sin(sl * Math.PI) * 3;
    g.save(); g.translate(px, py); K.note(g, 0, 0, S - 14, S - 14, C.white, { lw: 8, id: 211, off: 7 }); K.txt(g, 'a', 0, 4, 52, C.ink); K.txt(g, 'bound', 0, 64, 52, C.ink); g.restore();
    K.txt(g, 'missing for most of a century', 540, 830, 56, C.ink, { a: P(1, 1.6, 'out3') });
    const k = P(3.3, 3.9, 'outBack'); if (k > .01) K.tag(g, 'CLAIMED to fit', 540, 925, 560, 84, C.green, 48, { sc: k, rot: .012 });
  };
})();
