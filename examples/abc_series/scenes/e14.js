// e14: schematic bars c vs rad (no numbers); overshoot marked with pen bracket, bobbing orange '?', double-headed arrow 'how far?' (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e14 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const X0 = 100, WC = 860, WR = 400, BH = 115, YC = 430, YR = 690, XR = X0 + WR, XC = X0 + WC, XM = (XR + XC) / 2;
    const bar = (y, lab, maxW, col, p, la, id) => {
      K.txt(g, lab, X0, y - 34, 90, C.ink, { al: 'left', f: M, a: la });
      const w = maxW * p;
      if (w > 4) {
        g.fillStyle = col; g.fillRect(X0 + 9, y + 7, w, BH);
        K.rect(g, X0 + w / 2, y + BH / 2, w, BH, 8, C.ink, 1, id, { amp: 2 });
      }
    };
    bar(YC, 'c', WC, C.coral, .04 + .96 * P(0, 1.0, 'inOut3'), .35 + .65 * P(0, .3, 'out3'), 11);
    bar(YR, 'rad', WR, C.sky, P(1.2, 2.0, 'inOut3'), P(1.05, 1.4, 'out3'), 12);
    const gp = P(2.05, 2.5, 'out3');
    if (gp > .01) {
      K.line(g, XR, YC + BH + 8, XR, YR + BH + 10, 5, C.grey, gp, 13, { dash: [14, 12], amp: 1, one: true });
      K.line(g, XC, YC + BH + 8, XC, YR + BH - 15, 5, C.grey, gp, 14, { dash: [14, 12], amp: 1, one: true });
    }
    const bp = P(2.2, 2.85, 'inOut3');
    if (bp > .01) {
      K.stroke(g, [[XR + 4, YC - 14], [XR + 4, YC - 44], [XM - 16, YC - 44], [XM, YC - 74], [XM + 16, YC - 44], [XC - 4, YC - 44], [XC - 4, YC - 14]], 8, C.ink, bp, 15, { amp: 2 });
    }
    const qp = P(2.65, 3.15, 'outBack'), bob = Math.sin(t * 3.4) * 8;
    if (qp > .01) K.txt(g, '?', XM, 315 + bob, 260, C.orange, { sc: qp });
    const ap = P(3.05, 3.6, 'out3'), ay = YR + BH / 2;
    if (ap > .01) {
      K.arrow(g, XR + 12, ay, XC - 12, ay, 8, C.ink, ap, 16);
      const lh = Math.min(1, ap * 3.5);
      K.line(g, XR + 12, ay, XR + 12 + 27, ay - 18, 8, C.ink, lh, 17, { amp: 1 });
      K.line(g, XR + 12, ay, XR + 12 + 27, ay + 18, 8, C.ink, lh, 19, { amp: 1 });
    }
    const lp = P(3.25, 3.7, 'out3');
    if (lp > .01) {
      K.hl(g, XM, ay + 128, 355, 76, C.mustard, P(3.35, 3.85, 'out3'), .65);
      K.txt(g, 'how far?', XM, ay + 152, 70, C.ink, { a: lp });
    }
    K.line(g, XM - 155, ay + 174, XM + 155, ay + 177, 7, C.coral, P(3.8, 4.3, 'out3'), 18, { amp: 2.5 });
  };
})();
