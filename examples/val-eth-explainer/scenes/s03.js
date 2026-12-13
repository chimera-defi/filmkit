// s03.js: Three curves — BN254 (ZK proofs), BLS12-381 (validators), secp256k1 (wallets)
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s03 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, ob = FK.ease.outBack, cl = FK.clamp;
    K.dust(g, t, 24);
    const cards = [
      {
        x: 142, y: 210, w: 230, h: 240,
        col: C.coral, label: 'BN254',
        lines: ['ZK proofs / Tornado Cash', 'EF Dec 6: insecure', 'NOT ETH accounts'],
        tag: 'ZK PROOFS', tcol: C.orange,
      },
      {
        x: 427, y: 210, w: 230, h: 240,
        col: C.cobalt, label: 'BLS12-381',
        lines: ['Validator signing', 'Vitalik: nation-state reach', 'Not comfortably safe'],
        tag: 'VALIDATORS', tcol: C.mustard,
      },
      {
        x: 712, y: 210, w: 230, h: 240,
        col: C.green, label: 'secp256k1',
        lines: ['Wallet key (ECDSA)', 'Signs transactions', 'EF: no action needed'],
        tag: 'WALLETS', tcol: C.green,
      },
    ];
    cards.forEach((c, i) => {
      const delay = ob(cl((t - i * 0.2) / 0.5));
      K.note(g, c.x, c.y, c.w, c.h, c.col, { a: delay, border: 7, sc: 0.9 + 0.1 * delay });
      K.txt(g, c.label, c.x, c.y - 80, 28, C.ink, { a: delay, w: 900 });
      c.lines.forEach((line, j) => {
        const lp = e3(cl((t - 0.4 - i * 0.2 - j * 0.08) / 0.35));
        K.txt(g, line, c.x, c.y - 36 + j * 32, 17, j === 2 ? C.grey : C.ink, { a: lp });
      });
      K.tag(g, c.tag, c.x, c.y + 100, 190, 36, c.tcol, 15, { a: delay, border: 4 });
    });
    const bp = e3(cl((t - 1.3) / 0.5));
    K.txt(g, 'Three curves. Same hard problem. Different threat levels.', 427, 435, 19, C.grey, { a: bp, w: 900 });
    K.txt(g, 'Source: EF Dec 6 blog · Drake Dec 3 · pq.ethereum.org', 427, 460, 15, C.grey, { a: bp * 0.7 });
  };
})();
