// s07.js: Drake Dec 3 — AI-found classical attack on EC discrete log
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s07 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, 'Drake Dec 3, 2026', 427, 44, 26, C.orange, { a: e3(cl(t / 0.35)), w: 900 });
    K.txt(g, 'AI-found improved classical attack on elliptic curve discrete log', 427, 76, 18, C.ink, { a: e3(cl((t - 0.1) / 0.4)), w: 820 });
    // Three-curve threat table
    const rows = [
      { curve: 'BN254', threat: 'EF Dec 6: insecure. ZK proofs / Tornado Cash. NOT validator keys.', col: C.coral, tcol: C.coral },
      { curve: 'BLS12-381', threat: 'Vitalik: "maybe within nation-state reach, no longer comfortably safe"', col: C.mustard, tcol: C.mustard },
      { curve: 'secp256k1', threat: 'EF Dec 6: no action needed for accounts', col: C.green, tcol: C.green },
    ];
    rows.forEach((r, i) => {
      const rp = e3(cl((t - 0.5 - i * 0.25) / 0.4));
      const y = 148 + i * 72;
      K.note(g, 427, y, 760, 56, r.col, { a: rp * 0.18, border: 3 });
      K.txt(g, r.curve, 120, y, 22, r.tcol, { a: rp, w: 900, al: 'left' });
      K.txt(g, r.threat, 490, y, 17, C.ink, { a: rp, w: 540, al: 'left' });
    });
    // Drake's caveats
    const dp = e3(cl((t - 1.3) / 0.45));
    K.note(g, 427, 358, 760, 52, C.violet, { a: dp, border: 5 });
    K.txt(g, '"Do not panic. Do not rush." — Drake', 427, 347, 18, C.ink, { a: dp, w: 740 });
    K.txt(g, 'Figures are "speculative best guesses." Window: "months at most."', 427, 367, 15, C.grey, { a: dp, w: 740 });
    // Verdict + Guillemet counter
    const np = e3(cl((t - 1.8) / 0.35));
    K.note(g, 427, 428, 760, 76, C.cobalt, { a: np * 0.2, border: 4 });
    K.txt(g, 'VERDICT (Dec 2026):', 427, 404, 13, C.cobalt, { a: np, w: 740 });
    K.txt(g, 'No public break of BLS12-381 known, Dec 2026. OpenAI/Anthropic Dec 5:', 427, 420, 13, C.ink, { a: np, w: 740 });
    K.txt(g, 'undisclosed weaknesses in classical crypto without naming a curve. Exposure: unknown.', 427, 434, 13, C.grey, { a: np, w: 740 });
    K.txt(g, 'Guillemet: CurveSmash 169/0, 2^108 RAM. "don\'t panic, don\'t trust, verify."', 427, 450, 13, C.grey, { a: np, w: 740 });
    K.txt(g, 'Source: @drakefjustin Dec 3 · EF Dec 6 · @VitalikButerin Dec 6 · @P3b7_ Dec 6', 427, 468, 12, C.grey, { a: np * 0.6 });
  };
})();
