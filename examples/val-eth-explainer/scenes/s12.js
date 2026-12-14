// s12.js: Credits — primary sources
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s12 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    K.txt(g, 'Primary sources', 427, 36, 24, C.grey, { a: e3(cl(t / 0.35)), w: 900 });
    const people = [
      { handle: '@drakefjustin',    name: 'Justin Drake',      role: 'EF researcher — Dec 3 (reported by outlets)', col: C.orange },
      { handle: '@preston_vanloon', name: 'Preston Van Loon',  role: 'Prysm lead — Dec 12 post (full)',           col: C.cobalt },
      { handle: '@jchaskin22',      name: 'jchaskin22',        role: 'Ethereum researcher — Dec 12 opener',       col: C.mustard },
      { handle: '@donnoh_eth',      name: 'donnoh_eth',        role: 'Dec 12 (full)',                             col: C.green },
      { handle: '@P3b7_',           name: 'Charles Guillemet', role: 'Ledger CTO — Dec 6 opener',                 col: C.violet },
    ];
    people.forEach((p, i) => {
      const pp = e3(cl((t - 0.2 - i * 0.22) / 0.4));
      const y = 92 + i * 68;
      K.note(g, 427, y, 760, 52, p.col, { a: pp * 0.2, border: 3 });
      K.txt(g, p.handle, 100, y, 18, p.col, { a: pp, w: 900, al: 'left' });
      K.txt(g, p.name, 310, y - 10, 17, C.ink, { a: pp, al: 'left' });
      K.txt(g, p.role, 310, y + 12, 14, C.grey, { a: pp, al: 'left' });
    });
    const fp = e3(cl((t - 1.7) / 0.35));
    K.txt(g, 'pq.ethereum.org · EIP-8483 · EIP-8530 · consensus-specs #5975', 427, 445, 14, C.grey, { a: fp * 0.7 });
  };
})();
