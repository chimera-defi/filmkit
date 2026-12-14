// s01.js: Title — "Your Validator Keys" / 0x00·0x01·0x02 hook
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s01 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 36);
    // Frame 0: title fully visible immediately
    const sc = 0.96 + 0.04 * e3(cl(t / 0.6));
    g.save(); g.translate(427, 170); g.scale(sc, sc); g.translate(-427, -170);
    K.txt(g, 'YOUR VALIDATOR KEYS', 427, 170, 56, C.ink, { w: 900 });
    g.restore();
    // Subtitle row: three prefix tags (stagger in after title)
    const tags = [
      { label: '0x00', col: C.coral,   x: 190 },
      { label: '0x01', col: C.cobalt,  x: 427 },
      { label: '0x02', col: C.green,   x: 664 },
    ];
    tags.forEach(({ label, col, x }, i) => {
      const delay = e3(cl((t - i * 0.1) / 0.35));
      K.tag(g, label, x, 265, 190, 68, col, 32, { a: delay });
    });
    // Tagline
    const tl = e3(cl((t - 0.4) / 0.4));
    K.txt(g, 'What they really are — and what to do', 427, 360, 26, C.grey, { a: tl });
    // Underline accent
    K.line(g, 150, 378, 704, 378, 4, C.orange, tl);
  };
})();
