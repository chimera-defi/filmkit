// z01: hook. A calendar page (DEC 7) and a stick mathematician jumping with joy, confetti falling (5 s). Visible from frame 0.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, cols = [C.orange, C.cobalt, C.mustard, C.green, C.coral, C.violet];
    // calendar page
    const cp = .8 + .2 * P(0, .3, 'outBack');
    g.save(); g.translate(540, 215); g.rotate(-.02); g.scale(cp, cp);
    K.note(g, 0, 0, 560, 330, C.white, { lw: 8, id: 61 });
    g.fillStyle = C.orange; g.fillRect(-278, -163, 556, 100); K.line(g, -280, -62, 280, -64, 7, C.ink, P(0, .4, 'out3'), 62);
    K.txt(g, 'DEC 7, 2026', 0, -88, 62, C.ink); K.txt(g, 'a big', 0, 38, 92, C.ink); K.txt(g, 'math day', 0, 128, 92, C.ink);
    g.restore();
    // jumping stick mathematician
    const jump = Math.abs(Math.sin(t * 3.6)) * 70, y0 = 930 - jump, a = P(.15, 1.1, 'out3');
    K.circ(g, 540, y0 - 330, 62, 9, C.ink, a, 63); K.blob(g, 540, y0 - 330, 54, C.sky, { lw: 1, id: 64, a: .9 * a });
    K.line(g, 540, y0 - 268, 540, y0 - 90, 10, C.ink, a, 65);
    K.line(g, 540, y0 - 90, 470, y0, 10, C.ink, P(.3, .8, 'out3'), 66); K.line(g, 540, y0 - 90, 612, y0, 10, C.ink, P(.3, .8, 'out3'), 67);
    const w = Math.sin(t * 7.2) * 28;
    K.line(g, 540, y0 - 220, 440, y0 - 330 + w, 10, C.ink, P(.4, .9, 'out3'), 68); K.line(g, 540, y0 - 220, 640, y0 - 330 - w, 10, C.ink, P(.4, .9, 'out3'), 69);
    K.txt(g, '!!', 700, y0 - 360, 110, C.orange, { rot: .15, a: P(.5, .9, 'out3') });
    // confetti
    for (let i = 0; i < 22; i++) { const x = 70 + FK.hash(i, 1) * 940, sp = 90 + FK.hash(i, 2) * 90, y = ((FK.hash(i, 3) * 1040 + t * sp) % 1060) - 10, r = t * (2 + FK.hash(i, 4) * 3) + i;
      if (y > 380 && y < 900 && Math.abs(x - 540) < 190) continue; g.save(); g.translate(x, y); g.rotate(r); g.fillStyle = cols[i % 6]; g.fillRect(-11, -6, 22, 12); g.restore(); }
    const k = P(2.9, 3.5, 'outBack'); if (k > .01) K.tag(g, 'CLAIMED, not confirmed', 540, 440, 640, 80, C.coral, 44, { sc: k, rot: -.015 });
  };
})();
