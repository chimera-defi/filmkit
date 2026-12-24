// s10.js: PQ registration under draft EIP-8483 and spec #5975
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s10 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, 'Who can register a PQ key at Hegotá?', 427, 44, 28, C.mustard, { a: e3(cl(t / 0.35)), w: 900 });
    // 0x00 panel — locked
    const lp = e3(cl((t - 0.3) / 0.5));
    K.note(g, 210, 230, 350, 220, C.coral, { a: lp * 0.45, border: 5 });
    K.txt(g, '0x00', 210, 152, 38, C.dark, { a: lp, w: 900 });
    K.txt(g, '✗ Not eligible', 210, 192, 20, C.dark, { a: lp });
    K.txt(g, 'Cannot register PQ key (draft EIP-8483)', 210, 215, 17, C.ink, { a: lp });
    K.txt(g, 'No withdrawal address set', 210, 268, 15, C.ink, { a: lp });
    K.txt(g, '→ BLSToExecutionChange first', 210, 300, 16, C.mustard, { a: lp });
    K.txt(g, '(free, no exit, no downtime)', 210, 322, 14, C.ink, { a: lp });
    // 0x02 and the spec’s 0x01 provision
    const ep = e3(cl((t - 0.6) / 0.5));
    K.note(g, 644, 230, 350, 220, C.green, { a: ep * 0.45, border: 5 });
    K.txt(g, '0x01 and 0x02', 644, 152, 30, C.dark, { a: ep, w: 900 });
    K.txt(g, 'Can register a PQ key', 644, 186, 19, C.dark, { a: ep });
    K.txt(g, 'Draft EIP-8483 accepts both.', 644, 209, 16, C.ink, { a: ep });
    K.txt(g, '0x01 carry-over at the fork is open.', 644, 232, 16, C.ink, { a: ep });
    K.txt(g, 'Register when the contract goes live.', 644, 256, 15, C.ink, { a: ep });
    K.txt(g, 'EF target for Hegotá: Q1 2027', 644, 278, 15, C.ink, { a: ep });
    K.txt(g, 'Izar has no set date', 644, 299, 15, C.ink, { a: ep });
    // Footer
    const fp = e3(cl((t - 1.5) / 0.4));
    K.txt(g, 'Source: EIP-8483, EIP-8530 (drafts) · consensus-specs #5975', 427, 364, 14, C.ink, { a: fp * 0.7 });
  };
})();
