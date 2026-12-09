// s01.js: Frame 0 hero — Frey elliptic curve y^2 = x(x - a)(x + b) & Szpiro title card.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s01 = (g, t, K) => {
    const C = K.C;
    // Subtle drifting ticks
    for (let i = 0; i < 48; i++) {
      const x = (FK.hash(i, 1) * 1080 + t * (20 + FK.hash(i, 3) * 35)) % 1080;
      const y = 50 + FK.hash(i, 2) * 920;
      g.fillStyle = 'rgba(244,241,234,.12)';
      g.fillRect(x, y, 5, 5);
    }

    // Top badge
    K.tag(g, 'CHAPTER A  ·  SZPIRO', 540, 115, 540, 74, C.orange, 36);

    // Central dark steel plot card with glowing elliptic curve
    K.note(g, 540, 480, 900, 520, C.panel, { bc: C.white, border: 12 });

    // Axes inside card
    const cx = 530, cy = 480;
    K.line(g, 130, cy, 950, cy, 3, 'rgba(244,241,234,.22)', 1);
    K.line(g, cx, 250, cx, 710, 3, 'rgba(244,241,234,.22)', 1);

    // Animated subtle breathing on the Frey curve roots
    const pulse = 0.08 * Math.sin(t * 2.2);
    const e1 = -2.15 - pulse, e2 = 0, e3 = 1.15 + pulse;
    const clip = [110, 235, 860, 490];
    // Glow pass + crisp pass
    K.ecurve(g, cx, cy, 135, 85, e1, e2, e3, C.orange, 18, { clip, xmax: 3.4, a: 0.25 });
    K.ecurve(g, cx, cy, 135, 85, e1, e2, e3, C.orange, 8, { clip, xmax: 3.4 });

    // Three roots highlighted
    const roots = [
      { x: e1, lbl: '-b', col: C.cobalt },
      { x: e2, lbl: '0',  col: C.mustard },
      { x: e3, lbl: '+a', col: C.green },
    ];
    roots.forEach(r => {
      const px = cx + r.x * 135;
      K.blob(g, px, cy, 15, r.col);
      K.txt(g, r.lbl, px, cy + 56, 36, C.ink);
    });

    // Bottom hero equation banner
    K.tag(g, 'y² = x(x − a)(x + b)', 540, 865, 860, 128, C.cobalt, 64);
  };
})();
