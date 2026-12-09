// v06.js: Vojta's Master Inequality — one height-vs-conductor inequality implying abc, Faltings, Bombieri-Lang.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v06 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 44);

    // Master formula card at top
    const pTop = ob(cl(t / 0.42));
    K.note(g, 540, 275, 920, 275, C.violet, { sc: pTop, border: 14 });
    K.txt(g, "VOJTA'S MAIN INEQUALITY", 540, 198, 42, C.mustard, { sc: pTop });
    K.txt(g, 'm(D, P) + h_K(P) ≤ ε·h_A(P) + O(1)', 540, 298, 50, C.white, { sc: pTop });
    K.txt(g, 'proximity  +  canonical height  ≤  ampleness', 540, 366, 32, C.paper, { sc: pTop });

    // Three fan-out arrows to consequences
    const targets = [
      { x: 205, title: 'abc',           sub: 'X = ℙ¹',      col: C.orange,  t0: 1.15 },
      { x: 540, title: 'Faltings',      sub: 'Curves g≥2',  col: C.cobalt,  t0: 1.55 },
      { x: 875, title: 'Bombieri–',     sub: 'Lang (X)',    col: C.green,   t0: 1.95 },
    ];

    targets.forEach((tg, i) => {
      const ap = e3(cl((t - tg.t0 + 0.3) / 0.45));
      K.arrow(g, 540 + (i - 1) * 160, 428, tg.x, 575, 9, C.mustard, ap, 20 + i);
      const cp = ob(cl((t - tg.t0) / 0.4));
      if (cp > 0.01) {
        const bob = Math.sin(t * 2.4 + i * 1.2) * 5;
        K.note(g, tg.x, 700 + bob, 290, 210, tg.col, { sc: cp, border: 11, rot: (i - 1) * 0.025 });
        const tc = K.ink(tg.col);
        K.txt(g, tg.title, tg.x, 690 + bob, 50, tc, { sc: cp });
        K.txt(g, tg.sub, tg.x, 754 + bob, 36, tc, { sc: cp });
      }
    });

    const pNote = cl((t - 2.6) / 0.4);
    K.txt(g, 'CHOOSE THE VARIETY X  →  GET THE THEOREM', 540, 920, 38, C.ink, { a: pNote });
  };
})();
