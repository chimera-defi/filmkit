// s10.js: Not 0x00 is the firm PQ rule — register PQ key once EIP-8483 contract is live
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s10 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, 'Not 0x00: the PQ rule as drafted', 427, 44, 28, C.mustard, { a: e3(cl(t / 0.35)), w: 900 });
    // 0x00 panel — locked
    const lp = e3(cl((t - 0.3) / 0.5));
    K.note(g, 210, 230, 350, 220, C.coral, { a: lp * 0.45, border: 5 });
    K.txt(g, '0x00', 210, 130, 42, C.coral, { a: lp, w: 900 });
    K.txt(g, '✗ Not eligible', 210, 180, 20, C.coral, { a: lp });
    K.txt(g, 'Cannot register PQ key (draft EIP-8483)', 210, 215, 17, C.ink, { a: lp });
    K.txt(g, 'No withdrawal address set', 210, 268, 15, C.ink, { a: lp });
    K.txt(g, '→ BLSToExecutionChange first', 210, 300, 16, C.mustard, { a: lp });
    K.txt(g, '(free, no exit, no downtime)', 210, 322, 14, C.ink, { a: lp });
    // 0x01 / 0x02 panel — eligible
    const ep = e3(cl((t - 0.6) / 0.5));
    K.note(g, 644, 230, 350, 220, C.green, { a: ep * 0.45, border: 5 });
    K.txt(g, '0x01 / 0x02', 644, 130, 36, C.green, { a: ep, w: 900 });
    K.txt(g, '✓ Eligible', 644, 180, 20, C.green, { a: ep });
    K.txt(g, 'Register PQ key when', 644, 215, 17, C.ink, { a: ep });
    K.txt(g, 'EIP-8483 contract is live', 644, 238, 17, C.ink, { a: ep });
    K.txt(g, 'Planned for Hegóta (no fork date)', 644, 268, 15, C.ink, { a: ep });
    K.txt(g, 'specs #5975: 0x01 also accepted', 644, 290, 15, C.ink, { a: ep });
    // Footer
    const fp = e3(cl((t - 1.5) / 0.4));
    K.txt(g, 'Source: EIP-8483, EIP-8530 (drafts) · consensus-specs #5975', 427, 392, 15, C.ink, { a: fp * 0.7 });
  };
})();
