// s07.js: Drake Dec 3 — unpublished claim about classical algorithms
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s07 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, 'Justin Drake’s X post · Dec 3, 2026', 427, 44, 26, C.orange, { a: e3(cl(t / 0.35)), w: 900 });
    K.txt(g, 'Drake says AI improved a classical attack on elliptic curves. Details unpublished.', 427, 76, 18, C.ink, { a: e3(cl((t - 0.1) / 0.4)), w: 820 });
    // Three-curve threat table
    const rows = [
      { curve: 'BN254', threat: 'EF Dec 6: insecure. NOT validators.', col: C.coral, tcol: C.dark },
      { curve: 'BLS12-381', threat: 'Vitalik: “no longer comfortably safe”', col: C.mustard, tcol: C.dark },
      { curve: 'secp256k1', threat: 'EF: BN254 does not affect wallets.', col: C.green, tcol: C.dark },
    ];
    rows.forEach((r, i) => {
      const rp = e3(cl((t - 0.5 - i * 0.25) / 0.4));
      const y = 120 + i * 65;
      K.note(g, 427, y, 760, 56, r.col, { a: rp * 0.45, border: 3 });
      K.txt(g, r.curve, 120, y, 22, r.tcol, { a: rp, w: 900, al: 'left' });
      K.txt(g, r.threat, 490, y, 15, C.ink, { a: rp, w: 310, al: 'left' });
    });
    // Drake's caveats — center y=311, h=46, clears the row above and the box below
    const dp = e3(cl((t - 1.3) / 0.45));
    K.note(g, 427, 311, 760, 46, C.violet, { a: dp, border: 5 });
    K.txt(g, '"Do not panic. Do not rush." — Drake', 427, 304, 17, C.ink, { a: dp, w: 740 });
    K.txt(g, 'Drake called the figures “speculative best guesses” and urged custodians to rotate keys.', 427, 323, 16, C.ink, { a: dp, w: 740 });
    // BLS status and estimates for the other two curves — center y=370, h=50
    const np = e3(cl((t - 1.8) / 0.35));
    K.note(g, 427, 370, 760, 50, C.cobalt, { a: np * 0.65, border: 4 });
    K.txt(g, 'No public break of BLS12-381 is known as of Dec 2026.', 427, 364, 18, C.ink, { a: np, w: 740 });
    K.txt(g, 'Vitalik: BN254 ~78 bits · Drake: secp256k1 ~85 bits (conditional example)', 427, 387, 18, C.ink, { a: np, w: 740 });
    K.txt(g, 'Source: @drakefjustin Dec 3 · EF Dec 6 · @VitalikButerin Dec 6', 427, 409, 12, C.ink, { a: np * 0.85 });
  };
})();
