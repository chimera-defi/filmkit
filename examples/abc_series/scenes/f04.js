// f04: dot grid, only a few coloured.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.f04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, hot = { '3,2': C.mustard, '9,6': C.coral, '5,8': C.sky };
    for (let r = 0; r < 10; r++) for (let c = 0; c < 14; c++) { const x = 100 + c * 68.5, y = 160 + r * 74, p = P(c * .03 + r * .03, c * .03 + r * .03 + .35, 'outBack'); if (p < .01) continue;
      const k = c + ',' + r, h = hot[k], n = Object.keys(hot).indexOf(k), hp = h ? P(1.6 + n * .9, 2.1 + n * .9, 'outBack') : 0;
      K.blob(g, x, y, (h ? 22 + 12 * hp : 22) * p, h && hp > .3 ? h : C.grey, { lw: 4, id: 340 + r * 14 + c, a: h ? 1 : .8 }); }
    const k = P(3.4, 4, 'outBack'); if (k > .01) K.tag(g, 'rare', 540, 940, 380, 100, C.mustard, 70, { sc: k, rot: -.02, id: 335 });
  };
})();
