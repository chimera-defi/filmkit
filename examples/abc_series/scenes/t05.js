// t05: Proofs posted 14 Dec, computer-checked (3 s). A white Lean file page with grey statement bars, ':= proof' highlighted, and a pen arrow to it.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    const pop = P(0, .42, 'outBack');
    g.save(); g.translate(540, 415 + bob); g.rotate(-.016); g.scale(.9 + .1 * pop, .9 + .1 * pop);
    K.note(g, 0, 0, 640, 700, C.white, { lw: 8, id: 51 });
    K.tag(g, 'Lean file', -155, -335, 310, 84, C.sky, 56, { rot: -.04, lw: 6, off: 6, id: 52 });
    const lens = [470, 405, 455, 355, 435, 290];
    lens.forEach((len, i) => {
      const y = -225 + i * 60, lp = P(.06 + i * .1, .38 + i * .1, 'out3');
      K.line(g, -245, y, -245 + len, y, 22, C.grey, lp, 60 + i, { amp: 2, one: true });
    });
    K.hl(g, 58, 190, 296, 100, C.green, P(1.05, 1.6, 'out3'), .92);
    K.txt(g, ':= proof', -245, 220, 92, C.ink, { al: 'left', f: 'DejaVu Sans Mono, monospace', a: P(.75, 1.1, 'out3') });
    g.restore();
    K.arrow(g, 645, 850, 610, 668, 11, C.orange, P(1.45, 1.95, 'out3'), 80, { amp: 2.5 });
    K.txt(g, 'computer check: passed', 540, 928, 60, C.ink, { a: P(1.5, 1.9, 'out3') });
    K.line(g, 685, 948, 888, 948, 8, C.orange, P(2.05, 2.65, 'out3'), 81, { amp: 2.5 });
  };
})();
