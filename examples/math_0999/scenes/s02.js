// s02.js: Beat 1 — 1/3 = 0.333… (card snaps in with crisp hit, repeating decimal strip).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s02 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'outBack') => FK.prog(t, a, b, e);
    K.scoreBar(g, 1, '1/3');

    // Main equation card snaps cleanly from 0.88 -> 1.0
    const sc = 0.88 + 0.12 * P(0, 0.26, 'outBack');
    K.tag(g, '1/3  =  0.333…', 540, 395, 890, 230, C.orange, 106, { sc, border: 12, r: 24 });

    // Repeating decimal tiles underneath
    K.txt(g, 'Every decimal place is a 3', 540, 608, 46, C.ink);
    const items = ['0.', '3', '3', '3', '3', '3', '…'];
    const tw = 108, gap = 22, startX = 540 - ((items.length - 1) * (tw + gap)) / 2;
    items.forEach((ch, i) => {
      const cx = startX + i * (tw + gap);
      const delay = i < 4 ? 0 : (i - 3) * 0.28;
      const p = i < 4 ? 1 : P(delay, delay + 0.25, 'outBack');
      if (p > 0.01) {
        const fill = i === 0 ? C.slate : (i === 6 ? C.cobalt : C.mustard);
        K.tag(g, ch, cx, 725, tw, 118, fill, 64, { sc: p, border: 7, r: 16 });
      }
    });

    // Running sum bar
    K.tag(g, 'Running sum:  0.333…', 540, 910, 740, 94, C.slate, 48, { border: 8, r: 18, tc: C.white });
  };
})();
