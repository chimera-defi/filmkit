// e20: would open many doors at once: four doors, each named by what it would give (5 s). All labelled "would".
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e20 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, D = [['Fermat', 'a second proof', C.sky], ['Mordell', 'find every point', C.mustard], ['Roth', 'find the exceptions', C.green], ['Skolem', 'will it hit zero?', C.coral]];
    D.forEach(([n, sub, fill], i) => { const x = 160 + i * 253, p = P(.2 + i * .35, .7 + i * .35, 'outBack'); if (p <= .01) return;
      g.save(); g.translate(x, 400); g.scale(p * 1.2, p * 1.2); g.fillStyle = fill; g.beginPath(); g.moveTo(-90 + 9, 170); g.lineTo(-90 + 9, -70); g.arc(9, -70, 90, Math.PI, 0); g.lineTo(90 + 9, 170); g.closePath(); g.fill();
      K.stroke(g, [[-90, 160], [-90, -70], [-60, -135], [0, -165], [60, -135], [90, -70], [90, 160], [-90, 160]], 8, C.ink, 1, 210 + i, { amp: 2 }); K.circ(g, 56, 40, 10, 6, C.ink, 1, 220 + i, { amp: 1 });
      const op = P(1.6 + i * .3, 2.2 + i * .3, 'inOut3'); if (op > .02) { g.fillStyle = C.ink; g.beginPath(); g.moveTo(-90, 160); g.lineTo(-90 + 150 * op, 160 - 20 * op); g.lineTo(-90 + 150 * op, -120 * op - 40); g.lineTo(-90, -70); g.closePath(); g.globalAlpha = .85; g.fill(); }
      g.restore(); K.txt(g, n, x, 690, 58, C.ink, { a: P(.6 + i * .35, 1 + i * .35, 'out3') });
      if (i == 0) K.txt(g, '2nd proof', x, 755, 56, C.ink, { a: P(2.6, 3.1, 'out3') }); });
    const k = P(2.9, 3.5, 'outBack'); if (k > .01) K.tag(g, 'WOULD, if the proofs hold', 540, 880, 940, 110, C.orange, 60, { sc: k, rot: -.012 });
  };
})();
