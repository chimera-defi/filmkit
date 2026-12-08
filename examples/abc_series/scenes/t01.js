// t01: Dec 7, 2026: a big claim (0-3 s). A tear-off calendar leaf; a pen circles the 7; marker highlights "abc".
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.2) * 5;
    const pop = P(0, .5, 'outBack');
    g.save(); g.translate(540, 450 + bob); g.rotate(-.035); g.scale(.85 + .15 * pop, .85 + .15 * pop); g.globalAlpha = Math.min(1, pop * 3);
    K.note(g, 0, 0, 640, 760, C.white, { lw: 8 });
    g.fillStyle = C.coral; g.fillRect(-320, -380, 640, 150); K.line(g, -322, -230, 322, -232, 7, C.ink, 1, 3);
    K.txt(g, 'DECEMBER 2026', 0, -280, 78, C.ink);
    [-230, 230].forEach((x, i) => K.circ(g, x, -392, 22, 7, C.ink, 1, 11 + i, { amp: 1.5 }));
    K.txt(g, '7', 0, 215, 480, C.ink);
    K.circ(g, 0, 40, 250, 14, C.orange, P(.5, 1.3, 'inOut3'), 21, { rx: .95, amp: 5 });
    g.restore();
    const hp = P(1.3, 2, 'out3');
    K.hl(g, 540, 905, 560, 120, C.mustard, hp); K.txt(g, 'abc', 540, 940, 130, C.ink, { a: P(1.2, 1.6, 'out3'), sc: .9 + .1 * P(1.2, 1.7, 'outBack') });
    K.line(g, 280, 975, 800, 978, 10, C.orange, P(1.9, 2.4, 'out3'), 31, { amp: 4 });
  };
})();
