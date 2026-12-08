// z06: passwords. A padlock with a green check; the claim has no known link to codes (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, p = P(0, .5, 'outBack'), by = Math.sin(t * 2) * 5;
    g.save(); g.translate(540, 420 + by); g.scale(.85 + .15 * p, .85 + .15 * p);
    K.stroke(g, [[-110, -110], [-110, -230], [-60, -300], [0, -318], [60, -300], [110, -230], [110, -110]], 24, C.ink, P(0, .6, 'out3'), 170, { amp: 2 });
    K.note(g, 0, 0, 380, 300, C.mustard, { lw: 9, id: 171 });
    K.blob(g, 0, -20, 36, C.ink, { lw: 1, id: 172 }); K.line(g, 0, 10, 0, 70, 20, C.ink, 1, 173, { amp: 1 });
    g.restore();
    const c = P(1, 1.7, 'out3'); if (c > .01) { K.blob(g, 770, 590, 80 * P(1, 1.4, 'outBack'), C.green, { lw: 8, id: 174 }); K.check(g, 770, 596, 44, 16, C.white, c, 175); }
    K.txt(g, 'bank logins, messages,', 540, 790, 56, C.ink, { a: P(1.6, 2.1, 'out3') }); K.txt(g, 'your passwords', 540, 856, 56, C.ink, { a: P(1.8, 2.3, 'out3') });
    const k = P(2.6, 3.2, 'outBack'); if (k > .01) K.tag(g, 'No link found to code-breaking', 540, 945, 900, 86, C.sky, 46, { sc: k, rot: -.01 });
  };
})();
