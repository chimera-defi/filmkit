// e01: a prime will not split up evenly (5 s). 6 dots split into 2 rows of 3; 7 dots leave one over.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, hh = FK.hash, M = 'DejaVu Sans Mono, monospace';
    const groups = [{ cx: 290, n: 6, col: C.sky, id: 1 }, { cx: 790, n: 7, col: C.mustard, id: 2 }];
    const mv = P(1.1, 2.2, 'inOut3');
    groups.forEach(G => {
      for (let i = 0; i < G.n; i++) {
        const fx = G.cx + ((i % 3) - 1) * 130, fy = i < 6 ? 260 + Math.floor(i / 3) * 140 : 540;
        const sx = G.cx + (hh(i + G.id * 9, 1) - .5) * 230, sy = 400 + (hh(i + G.id * 9, 2) - .5) * 260;
        const s = P(.05 + i * .06, .45 + i * .06, 'outBack'), x = FK.lerp(sx, fx, mv), y = FK.lerp(sy, fy, mv) + Math.sin(t * 2 + i) * 3;
        K.blob(g, x, y, 46 * s, i === 6 ? (mv > .9 ? C.coral : G.col) : G.col, { id: G.id * 20 + i });
      }
      K.rect(g, G.cx, 330, 420, 270, 6, C.grey, P(2.2, 2.8, 'out3'), G.id * 30, { amp: 2 });
    });
    K.txt(g, '6', 290, 840, 190, C.ink, { a: P(2.3, 2.7, 'out3') }); K.txt(g, '2 × 3', 290, 950, 84, C.cobalt, { f: M, a: P(2.5, 3, 'out3') });
    K.txt(g, '7', 790, 830, 170, C.ink, { a: P(2.3, 2.7, 'out3') });
    K.circ(g, 790, 540, 66, 8, C.coral, P(2.4, 3.1, 'out3'), 44); K.txt(g, 'one left over', 790, 665, 60, C.coral, { a: P(2.8, 3.2, 'out3') });
    const st = P(3.4, 3.9, 'outBack'); if (st > .01) K.tag(g, 'PRIME', 790, 935, 340, 100, C.orange, 76, { rot: -.05, sc: st });
    const sp = P(3.2, 3.7, 'out3'); K.txt(g, 'splits evenly', 290, 665, 60, C.ink, { a: sp });
  };
})();
