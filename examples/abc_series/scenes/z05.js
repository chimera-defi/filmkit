// z05: finitely many vs a bound. Coins on a line that runs into fog (how far?), then a flag: look only up to here (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.z05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, Y = 560;
    K.arrow(g, 60, Y, 1030, Y, 9, C.ink, P(0, 1.2, 'out3'), 150, { amp: 3 });
    [170, 330, 470].forEach((x, i) => { const p = P(.6 + i * .25, 1 + i * .25, 'outBack'); if (p > .01) K.blob(g, x, Y - 50, 34 * p, C.mustard, { lw: 6, id: 151 + i }); });
    // fog on the right
    const f = P(1.2, 2, 'out3'), fl = 1 - P(2.9, 3.4, 'out3') * .55; g.save(); g.globalAlpha *= f * fl;
    [[820, 540, 130], [920, 590, 110], [740, 600, 100], [880, 500, 90]].forEach(([x, y, r], i) => { g.fillStyle = C.grey; g.beginPath(); g.arc(x + Math.sin(t + i) * 6, y, r, 0, K.TAU); g.fill(); }); g.restore();
    const q = P(1.6, 2.1, 'out3'); K.txt(g, '?', 830, 590, 150, C.white, { a: q * fl });
    K.txt(g, 'a limited set of answers,', 540, 190, 62, C.ink, { a: P(1, 1.5, 'out3') }); K.txt(g, 'but how far out is the flag?', 540, 262, 62, C.ink, { a: P(1.4, 1.9, 'out3') });
    // flag
    const fp = P(2.8, 3.4, 'outBack'); if (fp > .01) { K.line(g, 650, Y, 650, Y - 200 * fp, 10, C.ink, 1, 160, { amp: 1.5 });
      g.fillStyle = C.green; g.beginPath(); g.moveTo(656, Y - 200 * fp); g.lineTo(656 + 160 * fp, Y - 172 * fp); g.lineTo(656, Y - 144 * fp); g.fill();
      K.stroke(g, [[656, Y - 200 * fp], [656 + 160 * fp, Y - 172 * fp], [656, Y - 144 * fp]], 7, C.ink, 1, 161, { amp: 1 }); }
    const c = P(3.4, 3.9, 'out3'); K.cross(g, 880, Y, 44, 12, C.coral, c, 162);
    const k = P(3.7, 4.3, 'outBack'); if (k > .01) K.tag(g, 'CLAIMED: nothing past the flag', 540, 880, 860, 92, C.green, 50, { sc: k, rot: .01 });
  };
})();
