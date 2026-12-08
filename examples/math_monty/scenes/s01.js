// s01.js: Frame 0 Hero + Beat 1 — Three steel doors 1, 2, 3 with 1/3 on Door 1 and 2/3 bracket over Doors 2+3.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s01 = (g, t, K) => {
    const C = K.C;

    // Subtle machined steel background ticks
    g.fillStyle = 'rgba(244,241,234,0.12)';
    for (let i = 0; i < 140; i++) {
      const x = (FK.hash(i, 1) * 1080 + t * (22 + FK.hash(i, 3) * 44)) % 1080;
      const y = 40 + FK.hash(i, 2) * 940;
      g.fillRect(x, y, 5 + FK.hash(i, 4) * 5, 5);
    }

    // Hero title card (full at Frame 0, gentle push)
    const z = 1 + 0.012 * Math.min(t, 3.5);
    K.tag(g, 'Why switching doubles your odds', 540, 148, 950 * z, 136 * z, C.orange, Math.round(52 * z), { border: 10, r: 22 });

    // Three bold die-cut steel doors: 1, 2, 3
    const xs = [200, 540, 880];
    const cy = 515, dw = 228, dh = 326;
    xs.forEach((cx, i) => {
      const bob = Math.sin(t * 2.8 + i * 1.1) * 4 * FK.clamp(t / 0.8);
      const isPick = i === 0;
      K.door(g, cx, cy + bob, dw, dh, i + 1, {
        accent: isPick ? C.orange : C.mustard,
        label: isPick ? 'YOUR PICK' : null,
        labelFill: C.orange,
        labelW: 210,
      });
    });

    // Door 1 probability badge: 1/3
    const p1 = 1 + 0.03 * Math.sin(t * 4.5) * Math.exp(-t * 0.2);
    K.tag(g, '1/3', 200, 818, 184, 96, C.orange, 62, { sc: p1, border: 9, r: 18 });

    // Bracket spanning Doors 2 + 3 with 2/3 badge
    K.bracket(g, 426, 994, 700, 32, C.mustard, 8);
    const p2 = 1 + 0.035 * Math.sin(t * 4.5 + 1.2) * Math.exp(-t * 0.15);
    K.tag(g, '2/3', 710, 822, 224, 98, C.mustard, 64, { sc: p2, border: 9, r: 18 });

    // Crisp sub-captions under the badges
    K.txt(g, 'CAR HERE?', 200, 926, 32, C.orange);
    K.txt(g, 'CAR IN THE OTHER TWO', 710, 926, 32, C.mustard);
  };
})();
