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
        n: '2', label: 'Move 0x00 → 0x01 now',
        detail: 'Use BLSToExecutionChange on the Ethereum Staking Launchpad.',
        detail2: 'Free. No exit. Your validator keeps attesting.',
        col: C.mustard,
      },
      {
        n: '3', label: 'Plan 0x01 → 0x02 for January',
        detail: '0x02 enables compounding and meets the draft EIP-8483 requirement.',
        detail2: 'The switch costs gas and cannot be undone.',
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
    K.note(g, 427, 367, 760, 44, C.orange, { a: fp, border: 4 });
    K.txt(g, 'The EF targets Hegotá on mainnet in Q1 2027. The transition fork has no date.', 427, 372, 15, C.dark, { a: fp, w: 720 });
    K.txt(g, 'Sources: Ethereum Staking Launchpad · EIP-8483 · EF Dec 8', 427, 408, 14, '#c8cde0', { a: fp * 0.7 });
  };
})();
