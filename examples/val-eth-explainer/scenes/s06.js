// s06.js: 0x01 → 0x02 — Pectra compounding AND prerequisite for PQ key registration
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s06 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, '0x01 → 0x02: Why it matters now', 427, 48, 30, C.ink, { a: e3(cl(t / 0.4)), w: 900 });
    const p0 = e3(cl((t - 0.3) / 0.4));
    const p1 = e3(cl((t - 0.65) / 0.5));
    const p2 = e3(cl((t - 1.0) / 0.4));
    const p3 = e3(cl((t - 1.3) / 0.4));
    // 0x01 card
    K.note(g, 115, 215, 190, 110, C.cobalt, { a: p0, border: 6 });
    K.txt(g, '0x01', 115, 203, 40, C.ink, { a: p0, w: 900 });
    K.txt(g, 'Rewards sweep >32 ETH', 115, 243, 15, C.ink, { a: p0 });
    K.txt(g, 'Max effective: 32 ETH', 115, 263, 15, C.grey, { a: p0 });
    // Arrow
    K.arrow(g, 215, 215, 300, 215, 4, C.mustard, p1, 1);
    // Consolidation box
    K.note(g, 400, 215, 170, 70, C.mustard, { a: p1, border: 5 });
    K.txt(g, 'Consolidation', 400, 203, 16, C.dark, { a: p1, w: 700 });
    K.txt(g, 'Request (EIP-7251)', 400, 223, 14, C.dark, { a: p1 });
    K.txt(g, '(pause: multi-val', 400, 236, 12, C.dark, { a: p1, w: 160 });
    K.txt(g, 'merge only)', 400, 251, 12, C.dark, { a: p1, w: 160 });
    // Arrow
    K.arrow(g, 490, 215, 575, 215, 4, C.mustard, p2, 2);
    // 0x02 card
    K.note(g, 700, 215, 220, 110, C.green, { a: p2, border: 6 });
    K.txt(g, '0x02', 700, 203, 40, C.ink, { a: p2, w: 900 });
    K.txt(g, 'Rewards compound', 700, 240, 15, C.ink, { a: p2 });
    K.txt(g, 'Max effective: 2048 ETH', 700, 260, 15, C.mustard, { a: p2 });
    // PQ prerequisite call-out
    K.note(g, 427, 348, 760, 72, C.orange, { a: p3, border: 5 });
    K.txt(g, 'EIP-8483 (draft): 0x01 or 0x02 can register PQ keys.', 427, 334, 19, C.dark, { a: p3, w: 700 });
    K.txt(g, '0x00 cannot. specs #5975 confirms 0x01 also accepted.', 427, 358, 19, C.dark, { a: p3, w: 700 });
    // Notes
    K.txt(g, 'No exit needed. 0x02 is not quantum-safe by itself —', 427, 410, 18, C.grey, { a: p3 });
    K.txt(g, '0x01 also qualifies (specs #5975). Not a PQ requirement.', 427, 432, 18, C.mustard, { a: p3 });
    K.txt(g, 'Source: EIP-7251, EIP-8483 (drafts) · eips.ethereum.org', 427, 458, 15, C.grey, { a: p3 * 0.7 });
  };
})();
