// r01.js: Frame 0 hero — zoomed number line on sqrt(2) with Pell convergents 3/2, 7/5, 17/12, 41/29.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r01 = (g, t, K) => {
    const C = K.C;
    for (let i = 0; i < 48; i++) {
      const x = (FK.hash(i, 1) * 1080 + t * (20 + FK.hash(i, 3) * 35)) % 1080;
      const y = 50 + FK.hash(i, 2) * 920;
      g.fillStyle = 'rgba(244,241,234,.12)';
      g.fillRect(x, y, 5, 5);
    }

    K.tag(g, 'CHAPTER B  ·  ROTH → SKOLEM', 540, 115, 680, 74, C.orange, 34);

    // Central number-line scope card
    K.note(g, 540, 475, 920, 500, C.panel, { bc: C.white, border: 12 });

    // Target vertical beam for sqrt(2)
    const cx = 540, ly = 515;
    K.line(g, cx, 265, cx, 690, 5, C.orange, 1, 0, { dash: [14, 10] });
    K.tag(g, '√2 ≈ 1.41421…', cx, 305, 420, 74, C.orange, 38);

    // Main number line
    K.line(g, 115, ly, 965, ly, 7, C.ink, 1);

    // Four Pell convergents hugging sqrt(2) from alternating sides
    const pulse = 1 + 0.04 * Math.sin(t * 2.5);
    const items = [
      { lbl: '3/2',   dx: 310,  y: 430, col: C.cobalt },
      { lbl: '7/5',   dx: -210, y: 605, col: C.green },
      { lbl: '17/12', dx: 125,  y: 430, col: C.mustard },
      { lbl: '41/29', dx: -68,  y: 605, col: C.coral },
    ];
    items.forEach(it => {
      const px = cx + it.dx * pulse;
      K.line(g, px, ly, px, it.y, 4, it.col, 1);
      K.blob(g, px, ly, 11, it.col);
      K.tag(g, it.lbl, px, it.y, 136, 64, it.col, 34, { border: 6, r: 14 });
    });

    // Bottom hero inequality banner
    K.tag(g, '|√2 − p/q|  <  1 / q²⁺ᵉ', 540, 865, 860, 128, C.cobalt, 60);
  };
})();
