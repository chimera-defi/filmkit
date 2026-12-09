// v01.js: Frame 0 Hero — Russian-doll / nested umbrella hierarchy: Vojta > Bombieri-Lang > Faltings > abc.
// Complete and punchy at t = 0 so Frame 0 is never blank.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v01 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3;
    K.dust(g, t, 50);

    const cx = 540, cy = 530;
    const pulse = (t * 0.65) % 1;
    K.ring(g, cx, cy, 445 + pulse * 34, 7, C.mustard, (1 - pulse) * 0.65);

    const breathe = 1 + 0.014 * Math.sin(t * 2.4);
    const layers = [
      { r: 430, yOff: 0,   col: C.violet,  label: 'VOJTA',          ly: 204, px: 76, tc: C.white },
      { r: 325, yOff: 74,  col: C.green,   label: 'BOMBIERI–LANG',  ly: 364, px: 50, tc: C.dark },
      { r: 222, yOff: 136, col: C.cobalt,  label: 'FALTINGS',       ly: 526, px: 48, tc: C.white },
      { r: 124, yOff: 196, col: C.orange,  label: 'abc',            ly: 752, px: 86, tc: C.dark },
    ];

    layers.forEach((L, i) => {
      const delay = i * 0.12;
      const settle = 0.96 + 0.04 * e3(cl((t - delay) / 0.45));
      const bob = Math.sin(t * 2.2 + i * 0.9) * 4;
      const r = L.r * settle * (i === 0 ? breathe : 1);
      K.blob(g, cx, cy + L.yOff + bob, r, L.col, { border: i === 0 ? 14 : 10 });
      K.txt(g, L.label, cx, L.ly + bob, L.px, L.tc);
    });

    // Top-right badge: CHAPTER C
    K.tag(g, 'MASTER KEY', 840, 96, 300, 68, C.mustard, 36, { rot: 0.03, border: 8, r: 14 });
  };
})();
