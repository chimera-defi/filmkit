// s04.js: 0x00 / 0x01 / 0x02 — WITHDRAWAL PREFIXES, not curves
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s04 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, ob = FK.ease.outBack, cl = FK.clamp;
    K.dust(g, t, 24);
    // Big corrective header
    const hp = e3(cl(t / 0.4));
    K.txt(g, 'NOT curves. NOT signing keys.', 427, 55, 30, C.orange, { a: hp, w: 900 });
    K.txt(g, 'WITHDRAWAL CREDENTIAL PREFIXES', 427, 95, 28, C.ink, { a: hp, w: 900 });
    // Three cards
    const cards = [
      {
        x: 148, label: '0x00', col: C.coral,
        sub: 'BLS key hash',
        note: 'Legacy, pre-Capella 2023',
        note2: 'No ETH address set yet',
        status: 'MIGRATE', scol: C.orange,
      },
      {
        x: 427, label: '0x01', col: C.cobalt,
        sub: 'ETH withdrawal address',
        note: 'Rewards auto-swept >32 ETH',
        note2: 'Set since Shapella Apr 2023',
        status: 'STANDARD', scol: C.mustard,
      },
      {
        x: 706, label: '0x02', col: C.green,
        sub: 'Compounding (Pectra)',
        note: 'Rewards compound in-place',
        note2: 'Max 2048 ETH (EIP-7251)',
        status: 'NEW', scol: C.green,
      },
    ];
    cards.forEach((c, i) => {
      const delay = ob(cl((t - 0.25 - i * 0.15) / 0.5));
      K.note(g, c.x, 265, 250, 240, c.col, { a: delay, border: 6, sc: 0.9 + 0.1 * delay });
      K.txt(g, c.label, c.x, 185, 44, C.ink, { a: delay, w: 900 });
      K.txt(g, c.sub, c.x, 228, 22, C.ink, { a: delay, w: 700 });
      K.line(g, c.x - 100, 243, c.x + 100, 243, 2, c.col, delay * 0.5);
      K.txt(g, c.note, c.x, 266, 18, C.grey, { a: delay });
      K.txt(g, c.note2, c.x, 290, 18, C.grey, { a: delay });
      K.tag(g, c.status, c.x, 352, 160, 36, c.scol, 18, { a: delay, border: 4 });
    });
    // Source line
    const sp = e3(cl((t - 1.3) / 0.4));
    K.txt(g, 'Source: ethereum.org/withdrawal-credentials', 427, 450, 18, C.grey, { a: sp * 0.7 });
  };
})();
