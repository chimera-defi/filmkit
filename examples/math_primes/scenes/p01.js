// p01.js: Frame 0 hero — big 60 steel card splitting into 2 · 2 · 3 · 5.
// Already complete and punchy at t = 0 so Frame 0 is never blank.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.p01 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    // Subtle drifting geometric ticks in the steel background
    for (let i = 0; i < 60; i++) {
      const x = (FK.hash(i, 1) * 1080 + t * (28 + FK.hash(i, 3) * 45)) % 1080;
      const y = 40 + FK.hash(i, 2) * 940;
      g.fillStyle = 'rgba(244,241,234,.14)';
      g.fillRect(x, y, 6, 6);
    }

    // Subtle slow push + tactile landing bounce at t = 0
    const z = 1 + .02 * Math.min(t, 2.5) + .018 * Math.sin(t * 10) * Math.exp(-t * 2.5);
    // Big 60 steel card (dark steel fill with orange border + crisp white numeral)
    K.note(g, 540, 235, 420 * z, 250 * z, C.steel, { bc: C.orange, border: 14 });
    K.txt(g, '60', 540, 235 + 68 * z, 196 * z, C.ink);

    // Split rays fanning from 60 down to the four prime cards
    const xs = [165, 415, 665, 915];
    const spread = 0.96 + 0.04 * e3(cl(t / 0.55));
    xs.forEach((tx, idx) => {
      const cx = 540 + (tx - 540) * spread;
      K.arrow(g, 540 + (idx - 1.5) * 46, 376, cx, 492, 8, C.orange, 1, 10 + idx);
    });

    // Four prime cards: 2 · 2 · 3 · 5
    const primes = [
      { v: '2', col: C.cobalt, rot: -0.04 },
      { v: '2', col: C.cobalt, rot: 0.025 },
      { v: '3', col: C.green,  rot: -0.025 },
      { v: '5', col: C.mustard, rot: 0.04 },
    ];
    primes.forEach((p, idx) => {
      const cx = 540 + (xs[idx] - 540) * spread;
      const bob = Math.sin(t * 3.2 + idx * 1.1) * 5;
      K.tag(g, p.v, cx, 610 + bob, 162, 186, p.col, 124, { rot: p.rot });
      if (idx < 3) {
        const mx = 540 + ((xs[idx] + xs[idx + 1]) / 2 - 540) * spread;
        K.txt(g, '·', mx, 635, 96, C.ink);
      }
    });

    // Bottom equation banner (always visible from frame 0; exponent form pops at t=2.1)
    const expP = ob(cl((t - 2.1) / 0.35));
    if (t < 2.1) {
      K.tag(g, '60  =  2 × 2 × 3 × 5', 540, 865, 860, 118, C.orange, 66);
    } else {
      K.tag(g, '60  =  2² × 3 × 5', 540, 865, 860, 118, C.orange, 68, { sc: 0.92 + 0.08 * expP });
    }
  };
})();
