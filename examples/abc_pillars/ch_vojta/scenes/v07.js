// v07.js: The 4-Layer Russian-Doll Stack: abc ⊂ Faltings ⊂ Bombieri-Lang ⊂ Vojta.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v07 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;
    K.dust(g, t, 42);

    const boxes = [
      { y: 520, w: 920, h: 820, col: C.violet, title: '4 · VOJTA CONJECTURE',       sub: 'Master inequality over all varieties', ty: 195, t0: 0.0 },
      { y: 585, w: 780, h: 630, col: C.green,  title: '3 · BOMBIERI–LANG',          sub: 'General-type surfaces & higher dim',   ty: 345, t0: 0.65 },
      { y: 650, w: 630, h: 440, col: C.cobalt, title: '2 · MORDELL / FALTINGS',     sub: 'Curves with 2+ holes (genus ≥ 2)',     ty: 500, t0: 1.35 },
      { y: 725, w: 460, h: 225, col: C.orange, title: '1 · abc CONJECTURE',         sub: '1D integer sums  a + b = c',           ty: 695, t0: 2.05 },
    ];

    boxes.forEach((b, i) => {
      const p = i === 0 ? 1 : ob(cl((t - b.t0) / 0.45));
      if (p <= 0.01) return;
      const bob = Math.sin(t * 2.2 + i * 0.8) * 3;
      K.note(g, 540, b.y + bob, b.w, b.h, b.col, { sc: p, border: 11, r: 26 });
      const tc = K.ink(b.col);
      K.txt(g, b.title, 540, b.ty + bob, i === 3 ? 46 : 48, tc, { sc: p });
      K.txt(g, b.sub, 540, b.ty + 52 + bob, 31, tc, { sc: p, a: 0.9 });
    });
  };
})();
