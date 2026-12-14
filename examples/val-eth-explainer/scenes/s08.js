// s08.js: PQ aggregation problem — 900k × 3 KB = impossible blocks; consolidation is the fix
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s08 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, 'The aggregation problem', 427, 44, 26, C.coral, { a: e3(cl(t / 0.35)), w: 900 });
    // TODAY: BLS aggregation
    const tp = e3(cl((t - 0.3) / 0.5));
    K.note(g, 210, 185, 360, 150, C.cobalt, { a: tp * 0.3, border: 4 });
    K.txt(g, 'TODAY: BLS', 210, 110, 20, C.cobalt, { a: tp, w: 900 });
    K.txt(g, '~715k validators', 210, 142, 17, C.ink, { a: tp });
    K.txt(g, '→ 1 × 96 bytes', 210, 166, 17, C.ink, { a: tp });
    K.txt(g, 'aggregation', 210, 190, 17, C.grey, { a: tp });
    K.txt(g, '✓ feasible', 210, 220, 20, C.green, { a: tp });
    // WITH PQ: no aggregation
    const pp = e3(cl((t - 0.7) / 0.5));
    K.note(g, 644, 185, 360, 150, C.coral, { a: pp * 0.3, border: 4 });
    K.txt(g, 'WITH PQ: leanXMSS', 644, 110, 20, C.coral, { a: pp, w: 900 });
    K.txt(g, '~715k validators', 644, 142, 17, C.ink, { a: pp });
    K.txt(g, '× ~2.2 KB each', 644, 166, 17, C.ink, { a: pp });
    K.txt(g, '= far beyond block limits', 644, 190, 17, C.coral, { a: pp });
    K.txt(g, '✗ impractical', 644, 220, 20, C.coral, { a: pp });
    // VS divider
    K.txt(g, 'VS', 427, 190, 24, C.grey, { a: e3(cl((t - 0.5) / 0.4)), w: 900 });
    // Fix: consolidation
    const fp = e3(cl((t - 1.3) / 0.45));
    K.note(g, 427, 360, 760, 70, C.green, { a: fp, border: 5 });
    K.txt(g, 'Fix: consolidation. 64 validators at 32 ETH → 1 at 2048 ETH.', 427, 350, 18, C.dark, { a: fp, w: 740 });
    K.txt(g, '63 signatures gone per consolidation. Fewer validators = PQ feasible for everyone.', 427, 374, 15, C.dark, { a: fp, w: 740 });
    K.txt(g, 'Source: @jchaskin22 Dec 12 2026 · pq.ethereum.org', 427, 408, 14, C.grey, { a: fp * 0.85 });
  };
})();
