// e07: Find the primes inside each number (5 s). Three columns under 2, 9, 11 with pen arrows to their prime tiles and a bottom tag.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e07 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const cols = [
      { n: '2', x: 200, col: C.orange, primes: [['2', 200]], tA: .35, tP: .75 },
      { n: '9', x: 540, col: C.green, primes: [['3', 448], ['3', 632]], tA: 1.45, tP: 1.90 },
      { n: '11', x: 880, col: C.sky, primes: [['11', 880]], tA: 2.60, tP: 3.00 },
    ];
    cols.forEach((c, i) => {
      const bob = Math.sin(t * 2.1 + i * 1.3) * 3.5;
      const topSc = .90 + .10 * P(i * .08, .35 + i * .08, 'outBack');
      g.save(); g.translate(c.x, 210 + bob); g.rotate((i - 1) * .018); g.scale(topSc, topSc);
      K.note(g, 0, 0, 210, 200, c.col, { lw: 8, id: 10 + i });
      K.txt(g, c.n, 0, 46, 130, C.ink, { f: M });
      g.restore();

      const ap = P(c.tA, c.tA + .45, 'inOut3');
      if (ap > .01) {
        if (c.primes.length === 1) {
          K.arrow(g, c.x, 332, c.x, 495, 9, C.ink, ap, 30 + i * 10);
        } else {
          K.arrow(g, c.x - 28, 332, c.primes[0][1], 495, 9, C.ink, ap, 40);
          K.arrow(g, c.x + 28, 332, c.primes[1][1], 495, 9, C.ink, P(c.tA + .08, c.tA + .52, 'inOut3'), 50);
        }
      }

      c.primes.forEach(([ps, px], k) => {
        const pp = P(c.tP + k * .14, c.tP + .40 + k * .14, 'outBack');
        if (pp <= .01) return;
        const pbob = Math.sin(t * 2.3 + i * 1.7 + k * 2.1) * 3;
        g.save(); g.translate(px, 615 + pbob); g.rotate((k ? .025 : -.02) * (i === 1 ? 1 : -1)); g.scale(pp, pp);
        K.note(g, 0, 0, 152, 152, c.col, { lw: 7, off: 8, id: 70 + i * 5 + k });
        K.txt(g, ps, 0, 34, 96, C.ink, { f: M });
        g.restore();
      });
    });

    const tg = P(3.45, 3.85, 'outBack');
    if (tg > .01) {
      const tbob = Math.sin(t * 2.0) * 3;
      K.tag(g, 'primes inside', 540, 865 + tbob, 560, 112, C.mustard, 60, { sc: FK.lerp(0.65, 1, tg), rot: -.014, id: 95 });
    }
  };
})();
