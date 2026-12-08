// b03: how X reacted (read by x-reach 12-08): most say "unverified / proofs blank"; a few mock the AI credit.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.b03 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 3;
    K.tag(g, 'On X, 7-8 Dec', 540, 90, 560, 90, C.mustard, 60, { sc: P(0, .5, 'outBack'), id: 1500 });
    [['Most', '"Unverified: the proofs are blank"', C.sky, 0], ['Some', 'Explainers: what "sorry" means', C.green, .6], ['A few', 'Mock the AI credit', C.coral, 1.2]].forEach(([a, b, c, d], i) => {
      const p = P(.3 + d, .9 + d, 'outBack'); if (p < .01) return; const q = Math.min(1, p * 2.5);
      g.save(); g.translate(540, 320 + i * 260 + bob * (i % 2 ? -1 : 1)); g.rotate(i % 2 ? .012 : -.012); g.scale(.85 + .15 * p, .85 + .15 * p); g.globalAlpha = q;
      K.note(g, 0, 0, 900, 220, c, { lw: 7, id: 1501 + i }); K.txt(g, a, 0, -36, 72, C.ink); K.txt(g, b, 0, 52, 46, C.ink); g.restore();
    });
  };
})();
