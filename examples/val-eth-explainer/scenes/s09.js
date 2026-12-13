// s09.js: ETH PQ plan — leanXMSS + EIP-8530, PQ-Orbit: 6,144 finality validators
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s09 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, "Ethereum's PQ Plan", 427, 44, 28, C.orange, { a: e3(cl(t / 0.35)), w: 900 });
    // Three plan cards
    const cards = [
      {
        x: 160, y: 210, w: 260, h: 160,
        col: C.violet, label: 'leanXMSS',
        lines: ['Hash-based signatures', 'Quantum-safe', '~23× larger than BLS', 'No native aggregation'],
      },
      {
        x: 427, y: 210, w: 260, h: 160,
        col: C.mustard, label: 'EIP-8530 (draft)',
        lines: ['BLS → leanXMSS', 'Hard fork required', 'Izar fork (after Hegotá)', 'No fork date'],
      },
      {
        x: 694, y: 210, w: 260, h: 160,
        col: C.cobalt, label: 'PQ-Orbit',
        lines: ['6,144 finality validators', 'STARK proofs aggregate', 'Replaces BLS aggregation', 'Under development'],
      },
    ];
    cards.forEach((c, i) => {
      const cp = e3(cl((t - 0.3 - i * 0.22) / 0.5));
      K.note(g, c.x, c.y, c.w, c.h, c.col, { a: cp, border: 6 });
      K.txt(g, c.label, c.x, c.y - 68, 20, C.ink, { a: cp, w: 900 });
      c.lines.forEach((line, j) => {
        const lp = e3(cl((t - 0.5 - i * 0.2 - j * 0.07) / 0.3));
        K.txt(g, line, c.x, c.y - 24 + j * 28, 15, j >= 2 ? C.grey : C.ink, { a: lp });
      });
    });
    const fp = e3(cl((t - 1.6) / 0.4));
    K.txt(g, 'Source: pq.ethereum.org · EIP-8530 · consensus-specs #5975', 427, 455, 14, C.grey, { a: fp * 0.7 });
  };
})();
