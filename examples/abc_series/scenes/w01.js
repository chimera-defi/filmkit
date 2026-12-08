// w01: the sum card 3 + 125 = 128 pops big on a mustard sticky, underline draws on.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.w01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const card = (x, y, s, id, rot) => { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); g.font = "900 44px Inter, sans-serif"; const w = g.measureText("3 + 125 = 128").width, f = Math.min(1, 276 / w); K.txt(g, "3 + 125 = 128", 0, 16 * f, 44 * f, C.ink); g.restore(); };
    const p = P(0, .6, 'outBack'), bob = Math.sin(t * 2.2) * 4;
    if (p > .01) card(540, 560 + bob, 3.3 * p, 800, -.02);
    K.line(g, 150, 780, 930, 786, 10, C.orange, P(.8, 1.6, 'out3'), 801, { amp: 3 });
  };
})();
