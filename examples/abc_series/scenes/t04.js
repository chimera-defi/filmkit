// t04: 41 files state the claims (9-12 s... any 3 s slot). A grid of 41 small file pages pops in; the big number reads 41 throughout.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, hh = FK.hash, fills = [C.mustard, C.sky, C.coral, C.green, C.white];
    const COLS = 7, X0 = 135, PX = 135, Y0 = 400, PY = 108;
    for (let i = 0; i < 41; i++) {
      const d = .1 + i * .022, s = P(d, d + .35, 'outBack'); if (s <= 0.01) continue;
      const x = X0 + (i % COLS) * PX, y = Y0 + Math.floor(i / COLS) * PY, bob = Math.sin(t * 2 + i) * 2.5;
      g.save(); g.translate(x, y + bob); g.rotate((hh(i, 5) - .5) * .09); g.scale(s, s);
      K.note(g, 0, 0, 84, 96, fills[i % 5], { lw: 5, off: 6, r: 6, id: i + 40 });
      [-22, -4, 14].forEach((yy, k) => K.line(g, -22, yy, 22 - k * 8, yy, 5, C.ink, 1, i * 3 + k, { amp: 1, one: true }));
      g.restore();
    }
    K.hl(g, 540, 330, 330, 22, C.mustard, P(1.6, 2.1, 'out3'), .9);
    // The total shows from the first frame so it never disagrees with the caption.
    K.txt(g, '41', 540, 312, 270, C.orange);
    K.txt(g, 'LEAN FILES', 540, 82, 60, C.ink);
  };
})();
