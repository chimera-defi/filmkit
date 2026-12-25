// v07.js: The fan — one Vojta inequality implies abc, Faltings and Bombieri-Lang; abc implies Mordell.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v07 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 42);

    // Master inequality card at top
    const pTop = ob(cl(t / 0.42));
    K.note(g, 540, 230, 920, 240, C.violet, { sc: pTop, border: 14 });
    K.txt(g, "VOJTA'S MAIN INEQUALITY", 540, 158, 40, C.mustard, { sc: pTop });
    K.txt(g, 'm(D, P) + h_K(P) ≤ ε·h_A(P) + O(1)', 540, 240, 46, C.white, { sc: pTop });
    K.txt(g, 'choose the variety X  →  get the theorem', 540, 300, 30, C.paper, { sc: pTop });

    // Fan-out arrows to consequences
    const targets = [
      { x: 205, title: 'abc',           sub: 'X = ℙ¹',       col: C.orange, t0: 1.15 },
      { x: 540, title: 'FALTINGS',      sub: 'curves g ≥ 2',  col: C.cobalt, t0: 1.55 },
      { x: 875, title: 'BOMBIERI–',     sub: 'LANG (X)',      col: C.green,  t0: 1.95 },
    ];
    targets.forEach((tg, i) => {
      const ap = e3(cl((t - tg.t0 + 0.3) / 0.45));
      K.arrow(g, 540 + (i - 1) * 160, 390, tg.x, 545, 9, C.mustard, ap, 20 + i);
      const cp = ob(cl((t - tg.t0) / 0.4));
      if (cp > 0.01) {
        const bob = Math.sin(t * 2.4 + i * 1.2) * 5;
        K.note(g, tg.x, 640 + bob, 290, 210, tg.col, { sc: cp, border: 11, rot: (i - 1) * 0.025 });
        const tc = K.ink(tg.col);
        K.txt(g, tg.title, tg.x, 630 + bob, 50, tc, { sc: cp });
        K.txt(g, tg.sub, tg.x, 694 + bob, 36, tc, { sc: cp });
      }
    });

    // abc implies Mordell: arrow from the abc box down to Mordell
    const mp = e3(cl((t - 2.6) / 0.5));
    if (mp > 0.01) {
      K.arrow(g, 205, 770, 205, 855, 9, C.coral, mp, 30);
      K.note(g, 205, 930, 290, 150, C.oxblood, { sc: mp, border: 11, rot: -0.015 });
      K.txt(g, 'MORDELL', 205, 912, 40, C.white, { sc: mp });
      K.txt(g, 'finitely many points', 205, 958, 22, C.paper, { sc: mp });
    }
  };
})();
