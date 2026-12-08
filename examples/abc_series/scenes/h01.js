// h01: a row of dominoes, the first marked abc, tipping one after another (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.h01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C;
    const Y = 760, N = 7, X0 = 140, DX = 128;
    K.line(g, 60, Y + 4, 1020, Y + 4, 9, C.ink, P(0, .8, 'out3'), 500, { amp: 2 });
    const cols = [C.orange, C.sky, C.mustard, C.green, C.coral, C.sky, C.mustard];
    for (let i = 0; i < N; i++) {
      const s = P(.1 + i * .06, .5 + i * .06, 'outBack'); if (s <= .01) continue;
      const fall = i === 0 ? P(1.0, 1.7, 'inOut3') : P(1.0 + i * .38, 1.7 + i * .38, 'inOut3'), ang = fall * .32 + (i === 0 ? 0 : 0);
      g.save(); g.translate(X0 + i * DX, Y); g.scale(s, s); g.rotate(ang);
      K.note(g, 0, -120, 74, 240, i === 0 ? C.orange : cols[i], { lw: 7, id: 510 + i, off: 7 });
      if (i === 0) K.txt(g, 'abc', 0, -110, 56, C.ink, { rot: -Math.PI / 2 });
      else for (let d = 0; d < 3; d++) K.blob(g, 0, -60 - d * 56, 7, C.ink, { lw: 3, id: 520 + i * 4 + d });
      g.restore(); }
    K.txt(g, 'one push', 540, 330, 80, C.ink, { a: P(.3, .8, 'out3') });
    K.arrow(g, 330, 400, 190, 520, 8, C.ink, P(.7, 1.3, 'out3'), 530, { amp: 2 });
  };
})();
