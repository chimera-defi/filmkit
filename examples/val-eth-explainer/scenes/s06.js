// s06.js: 0x01 → 0x02 — compounding and draft PQ registration rules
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
    K.txt(g, 'Max effective: 32 ETH', 115, 263, 15, C.ink, { a: p0 });
    // Arrow
    K.arrow(g, 215, 215, 300, 215, 4, C.mustard, p1, 1);
    // Consolidation box
    K.note(g, 400, 215, 200, 70, C.mustard, { a: p1, border: 5 });
    K.txt(g, 'Consolidation', 400, 203, 16, C.dark, { a: p1, w: 190 });
    K.txt(g, 'Request (EIP-7251)', 400, 223, 14, C.dark, { a: p1, w: 190 });
    K.txt(g, '(multi-val: source exits)', 400, 243, 11, C.dark, { a: p1, w: 185 });
    // Arrow
    K.arrow(g, 490, 215, 575, 215, 4, C.mustard, p2, 2);
    // 0x02 card
    K.note(g, 700, 215, 220, 110, C.green, { a: p2, border: 6 });
    K.txt(g, '0x02', 700, 203, 40, C.ink, { a: p2, w: 900 });
    K.txt(g, 'Rewards compound', 700, 240, 15, C.ink, { a: p2 });
    K.txt(g, 'Max effective: 2048 ETH', 700, 260, 15, C.mustard, { a: p2 });
    // Self-consolidation note — drawn after boxes so it is not covered
    const p1b = e3(cl((t - 0.9) / 0.4));
    K.txt(g, 'Self-consolidation: no exit or queue.', 427, 282, 16, '#c8cde0', { a: p1b * 0.85, w: 550 });
    K.txt(g, 'In-block processing, up to 2 requests per block.', 427, 300, 16, '#c8cde0', { a: p1b * 0.75, w: 550 });
    // PQ prerequisite call-out
    K.note(g, 427, 348, 760, 72, C.orange, { a: p3, border: 5 });
    K.txt(g, 'Draft EIP-8483 requires 0x02 for PQ key registration.', 427, 334, 19, C.dark, { a: p3, w: 700 });
    K.txt(g, 'Spec #5975 also accepts 0x01. Both exclude 0x00.', 427, 358, 19, C.dark, { a: p3, w: 700 });
    // Notes
    K.txt(g, 'Source: EIP-7251, draft EIP-8483 · specs #5975', 427, 405, 13, C.ink, { a: p3 * 0.7 });
  };
})();
