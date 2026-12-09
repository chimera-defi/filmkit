// s01.js: Hero frame (Frame 0 complete & bold) — Three die-cut steel cards 1/3 + 1/3 + 1/3 = ? with title "Why 0.999… = 1".
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s01 = (g, t, K) => {
    const C = K.C;
    // Subtle machined steel background ticks
    g.fillStyle = 'rgba(244,241,234,0.14)';
    for (let i = 0; i < 160; i++) {
      const x = (FK.hash(i, 1) * 1080 + t * (28 + FK.hash(i, 3) * 55)) % 1080;
      const y = 40 + FK.hash(i, 2) * 940;
      g.fillRect(x, y, 5 + FK.hash(i, 4) * 5, 5);
    }

    // Hero title card (always full at t=0, gentle push)
    const z = 1 + 0.014 * Math.min(t, 3);
    K.tag(g, 'Why 0.999… = 1', 540, 180, 900 * z, 152 * z, C.orange, Math.round(92 * z), { border: 11, r: 22 });

    // Three bold die-cut steel cards: 1/3 + 1/3 + 1/3
    const xs = [185, 540, 895];
    const accents = [C.orange, C.mustard, C.green];
    xs.forEach((cx, i) => {
      const bob = Math.sin(t * 3.2 + i * 1.1) * 5 * FK.clamp(t / 0.8);
      const cy = 480 + bob;
      K.note(g, cx, cy, 212, 232, C.slate, { border: 10, r: 22 });
      // Colored top bar inside steel card
      g.save();
      g.fillStyle = accents[i];
      g.beginPath(); g.roundRect(cx - 94, cy - 104, 188, 22, 8); g.fill();
      g.restore();
      K.txt(g, '1/3', cx, cy + 44, 102, C.white);
      if (i < 2) K.txt(g, '+', cx + 177, 505, 72, C.ink);
    });

    // Bottom "= ?" reveal row (present at Frame 0, subtle pulse on '?')
    const qPulse = 1 + 0.035 * Math.sin(t * 5.2) * Math.exp(-t * 0.25);
    K.txt(g, '=', 385, 845, 118, C.ink);
    K.tag(g, '?', 585, 808, 240, 186, C.mustard, 124, { sc: qPulse, border: 11, r: 22 });
  };
})();
