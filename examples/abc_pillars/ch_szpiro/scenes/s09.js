// s09.js: Bridge map — elliptic curves <-> integer sums (abc <-> Szpiro -> Fermat + Mordell).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s09 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, 'WHY SZPIRO MATTERS', 540, 115, 620, 80, C.green, 40);

    // Top pair: abc <-> Szpiro
    K.note(g, 275, 345, 390, 190, C.cobalt, { border: 12 });
    K.txt(g, 'abc', 275, 340, 74, C.white);
    K.txt(g, 'Integer sums', 275, 400, 32, C.sky);

    K.note(g, 805, 345, 390, 190, C.orange, { border: 12 });
    K.txt(g, 'SZPIRO', 805, 340, 66, C.dark);
    K.txt(g, 'Elliptic curves', 805, 400, 32, C.dark);

    // Bidirectional bridge arrows
    const bp = e3(cl((t - 0.4) / 0.6));
    K.arrow(g, 495, 320, 585, 320, 8, C.mustard, bp);
    K.arrow(g, 585, 370, 495, 370, 8, C.mustard, bp);

    // only the modified Szpiro form is equivalent to abc
    if (bp > 0) K.txt(g, 'modified form ⇔ abc', 540, 495, 34, C.mustard, { a: bp });

    // Downward arrows to consequences
    const dp = e3(cl((t - 1.2) / 0.6));
    K.arrow(g, 350, 460, 285, 620, 8, C.coral, dp);
    K.arrow(g, 730, 460, 795, 620, 8, C.green, dp);

    // Bottom left: Fermat
    const p1 = ob(cl((t - 1.7) / 0.4));
    if (p1 > 0) {
      K.note(g, 285, 760, 410, 220, C.panel, { bc: C.coral, border: 12, sc: 0.92 + 0.08 * p1 });
      K.txt(g, 'FERMAT', 285, 735, 54, C.coral);
      K.txt(g, 'Second route via', 285, 795, 30, C.ink);
      K.txt(g, 'Frey curves', 285, 835, 30, C.grey);
    }

    // Bottom right: Rational points
    const p2 = ob(cl((t - 2.1) / 0.4));
    if (p2 > 0) {
      K.note(g, 795, 760, 410, 220, C.panel, { bc: C.green, border: 12, sc: 0.92 + 0.08 * p2 });
      K.txt(g, 'POINTS', 795, 735, 54, C.green);
      K.txt(g, 'Heights & torsion', 795, 795, 30, C.ink);
      K.txt(g, 'on curves over ℚ', 795, 835, 30, C.grey);
    }
  };
})();
