// s11.js: What to do — check prefix, migrate if needed, no panic
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s11 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, 'What to do (read-only first)', 427, 44, 30, C.ink, { a: e3(cl(t / 0.4)), w: 900 });
    const steps = [
      {
        n: '1', label: 'Check your prefix',
        detail: 'beaconcha.in → validator → Deposits tab',
        detail2: 'No keys, no signing, no transactions.',
        col: C.cobalt,
      },
      {
        n: '2', label: 'If 0x00 → BLSToExecutionChange',
        detail: 'Free. No exit. Use Ethereum Staking Launchpad.',
        detail2: 'EIP-8483 (Hegotá): enables PQ key registration for 0x01/0x02.',
        col: C.mustard,
      },
      {
        n: '3', label: 'If 0x01 → plan 0x02 (optional)',
        detail: 'No rush. 0x01 also qualifies for PQ key registration.',
        detail2: 'EIP-8483 for Hegotá (no fork date).',
        col: C.green,
      },
    ];
    steps.forEach((s, i) => {
      const sp = e3(cl((t - 0.25 - i * 0.3) / 0.45));
      const y = 120 + i * 87;
      K.note(g, 427, y, 760, 82, s.col, { a: sp, border: 5 });
      K.tag(g, s.n, 68, y, 42, 42, s.col, 24, { a: sp, border: 4 });
      K.txt(g, s.label, 130, y - 20, 20, C.ink, { a: sp, w: 620, al: 'left' });
      K.txt(g, s.detail, 130, y + 4, 15, C.ink, { a: sp, al: 'left', w: 600 });
      K.txt(g, s.detail2, 130, y + 24, 15, C.ink, { a: sp * 0.85, al: 'left', w: 600 });
    });
    const fp = e3(cl((t - 1.6) / 0.4));
    K.note(g, 427, 375, 760, 44, C.orange, { a: fp, border: 4 });
    K.txt(g, '"Do not panic. Do not rush." 0x00→0x01 now (free); nothing else is urgent.', 427, 376, 15, C.dark, { a: fp, w: 720 });
    K.txt(g, 'Source: @drakefjustin Dec 3 2026', 427, 406, 14, '#c8cde0', { a: fp * 0.7 });
  };
})();
