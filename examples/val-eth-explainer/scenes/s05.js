// s05.js: 0x00 → 0x01 migration — no exit required
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s05 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, '0x00 → 0x01: No exit needed', 427, 52, 32, C.ink, { a: e3(cl(t / 0.4)), w: 900 });
    // Flow: 0x00 card → arrow → BLSToExecutionChange → arrow → 0x01 card
    const p0 = e3(cl((t - 0.3) / 0.4));
    const p1 = e3(cl((t - 0.65) / 0.5));
    const p2 = e3(cl((t - 1.0) / 0.4));
    const p3 = e3(cl((t - 1.3) / 0.4));
    // 0x00 card
    K.note(g, 130, 230, 190, 110, C.coral, { a: p0, border: 6 });
    K.txt(g, '0x00', 130, 218, 40, C.ink, { a: p0, w: 900 });
    K.txt(g, 'BLS key hash', 130, 258, 18, C.ink, { a: p0 });
    // Arrow 1
    K.arrow(g, 230, 230, 310, 230, 4, C.mustard, p1, 1);
    // BLSToExecutionChange box
    K.note(g, 427, 230, 200, 80, C.mustard, { a: p1, border: 5 });
    K.txt(g, 'BLSToExecution', 427, 218, 17, C.dark, { a: p1, w: 700 });
    K.txt(g, 'Change message', 427, 240, 17, C.dark, { a: p1, w: 700 });
    K.txt(g, 'Signed by withdrawal key', 427, 258, 14, C.dark, { a: p1, w: 190 });
    // Arrow 2
    K.arrow(g, 528, 230, 610, 230, 4, C.mustard, p2, 2);
    // 0x01 card
    K.note(g, 724, 230, 190, 110, C.cobalt, { a: p2, border: 6 });
    K.txt(g, '0x01', 724, 218, 40, C.ink, { a: p2, w: 900 });
    K.txt(g, 'ETH address set', 724, 258, 18, C.ink, { a: p2 });
    // Notes
    K.txt(g, 'Validator stays active throughout — no exit, no queue', 427, 318, 22, C.green, { a: p3, w: 700 });
    K.txt(g, 'One-way. Cannot be undone.', 427, 343, 18, C.orange, { a: p3 });
    K.txt(g, 'Source: ethereum.org/withdrawals-faq', 427, 364, 14, C.ink, { a: p3 * 0.7 });
    // "No exit" badge — center y=393, h=28 → spans y=379-407, within 412px clip
    const nx = e3(cl((t - 1.6) / 0.4));
    K.tag(g, 'NO EXIT', 427, 393, 180, 28, C.green, 20, { a: nx, border: 5 });
  };
})();
