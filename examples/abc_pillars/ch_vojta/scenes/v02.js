// v02.js: Bottom layer — abc controls 1D integer sums (a + b = c).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v02 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;
    K.dust(g, t, 40);

    // Dimension badge
    K.tag(g, 'DIMENSION 1 · INTEGER SUMS', 540, 128, 760, 82, C.steel, 42, { bc: C.orange, border: 9, tc: C.orange });

    // Big equation cards: a + b = c
    const p1 = ob(cl(t / 0.38));
    const p2 = ob(cl((t - 0.35) / 0.38));
    const p3 = ob(cl((t - 0.70) / 0.38));
    const bob = i => Math.sin(t * 2.6 + i * 1.1) * 5;

    K.tag(g, 'a', 195, 340 + bob(0), 185, 190, C.cobalt, 118, { sc: p1, rot: -0.03 });
    K.txt(g, '+', 362, 376, 108, C.ink, { a: p2 });
    K.tag(g, 'b', 530, 340 + bob(1), 185, 190, C.green, 118, { sc: p2, rot: 0.02 });
    K.txt(g, '=', 698, 376, 108, C.ink, { a: p3 });
    K.tag(g, 'c', 865, 340 + bob(2), 185, 190, C.orange, 118, { sc: p3, rot: -0.02 });

    // Concrete example strip: 1 + 4374 = 4375 -> rad = 210
    const pEx = ob(cl((t - 1.35) / 0.4));
    if (pEx > 0.01) {
      K.note(g, 540, 610, 880, 155, C.paper, { sc: pEx, border: 11 });
      K.txt(g, '1  +  2·3⁷  =  5⁴·7', 540, 594, 58, C.dark, { sc: pEx });
      K.txt(g, 'c = 4375   vs   rad(abc) = 210', 540, 658, 44, C.oxblood, { sc: pEx });
    }

    // Bottom abc inequality pill
    const pBot = ob(cl((t - 2.3) / 0.4));
    if (pBot > 0.01) {
      K.tag(g, 'c  <  K(ε) · rad(abc)¹⁺ᵉ', 540, 855, 840, 118, C.orange, 56, { sc: pBot });
    }
    // 1D line visual accent
    K.line(g, 110, 480, 970, 480, 6, C.grey, e3(cl((t - 0.8) / 0.6)), 5, { dash: [14, 14] });
  };
})();
