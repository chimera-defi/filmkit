// v01.js: Frame 0 hero — the fan: one Vojta inequality above abc, curves and surfaces; abc implies Mordell.
// Complete and punchy at t = 0 so Frame 0 is never blank.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v01 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3;
    K.dust(g, t, 50);

    const cx = 540, cy = 530;
    const pulse = (t * 0.65) % 1;
    K.ring(g, cx, cy, 445 + pulse * 34, 7, C.mustard, (1 - pulse) * 0.65);

    const settle = 0.96 + 0.04 * e3(cl(t / 0.45));

    // Master inequality card, centred
    K.note(g, 540, 300, 860, 200, C.violet, { sc: settle, border: 14 });
    K.txt(g, "VOJTA'S MAIN INEQUALITY", 540, 240, 38, C.mustard, { sc: settle });
    K.txt(g, 'm(D, P) + h_K(P) ≤ ε·h_A(P) + O(1)', 540, 310, 42, C.white, { sc: settle });

    // Fan boxes with arrows
    const targets = [
      { x: 205, title: 'abc',       sub: 'X = ℙ¹',       col: C.orange, dy: 0 },
      { x: 540, title: 'FALTINGS',  sub: 'curves g ≥ 2',  col: C.cobalt, dy: 40 },
      { x: 875, title: 'BOMBIERI–', sub: 'LANG (X)',      col: C.green,  dy: 80 },
    ];
    targets.forEach((tg, i) => {
      const bob = Math.sin(t * 2.2 + i * 0.9) * 4;
      K.arrow(g, 540 + (i - 1) * 150, 420, tg.x, 560 + tg.dy, 9, C.mustard, settle);
      K.note(g, tg.x, 690 + tg.dy + bob, 240, 160, tg.col, { sc: settle, border: 11, rot: (i - 1) * 0.02 });
      const tc = K.ink(tg.col);
      K.txt(g, tg.title, tg.x, 672 + tg.dy + bob, 42, tc, { sc: settle });
      K.txt(g, tg.sub, tg.x, 722 + tg.dy + bob, 28, tc, { sc: settle });
    });

    // abc implies Mordell
    K.arrow(g, 205, 875, 205, 905, 9, C.coral, settle);
    K.note(g, 205, 970, 240, 120, C.oxblood, { sc: settle, border: 11, rot: -0.015 });
    K.txt(g, 'MORDELL', 205, 955, 32, C.white, { sc: settle });
    K.txt(g, 'finitely many points', 205, 995, 18, C.paper, { sc: settle });

    // Top-right badge: CHAPTER C
    K.tag(g, 'MASTER KEY', 840, 96, 300, 68, C.mustard, 36, { rot: 0.03, border: 8, r: 14 });
  };
})();
