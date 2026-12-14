// s02.js: What is an elliptic curve? Draw y²=x³−3x+3, show P+Q=R
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s02 = (g, t, K) => {
    const C = K.C, e3 = FK.ease.out3, cl = FK.clamp;
    K.dust(g, t, 24);
    // Axes
    const ox = 230, oy = 240, sc = 44; // origin, scale px/unit
    const ap = e3(cl(t / 0.5));
    K.line(g, ox - 170, oy, ox + 170, oy, 2, C.grey, ap);
    K.line(g, ox, oy - 170, ox, oy + 170, 2, C.grey, ap);
    // Draw curve: y²=x³−3x+3 → sample y from x
    const curveP = e3(cl((t - 0.3) / 0.8));
    if (curveP > 0) {
      g.save(); g.globalAlpha = curveP;
      g.strokeStyle = C.cobalt; g.lineWidth = 3; g.lineJoin = 'round'; g.lineCap = 'round';
      // Upper branch
      g.beginPath();
      let first = true;
      for (let px = ox - 160; px <= ox + 160; px += 2) {
        const x = (px - ox) / sc;
        const ysq = x * x * x - 3 * x + 3;
        if (ysq < 0) { first = true; continue; }
        const y = Math.sqrt(ysq);
        const py = oy - y * sc;
        if (first) { g.moveTo(px, py); first = false; } else g.lineTo(px, py);
      }
      g.stroke();
      // Lower branch
      g.beginPath(); first = true;
      for (let px = ox - 160; px <= ox + 160; px += 2) {
        const x = (px - ox) / sc;
        const ysq = x * x * x - 3 * x + 3;
        if (ysq < 0) { first = true; continue; }
        const y = -Math.sqrt(ysq);
        const py = oy - y * sc;
        if (first) { g.moveTo(px, py); first = false; } else g.lineTo(px, py);
      }
      g.stroke();
      g.restore();
    }
    // Points P, Q, R', P+Q
    // Secant through P(x=-1.2) and Q(x=1.5) hits upper curve at R'(x≈-0.2).
    // P+Q = reflection of R' across the x-axis (lower branch).
    const pp = e3(cl((t - 0.9) / 0.4));
    if (pp > 0) {
      const pDot = (() => { const x=-1.2, ysq=x*x*x-3*x+3; return { px: ox+x*sc, py: oy-Math.sqrt(Math.max(0,ysq))*sc, label:'P', col:C.orange }; })();
      const qDot = (() => { const x= 1.5, ysq=x*x*x-3*x+3; return { px: ox+x*sc, py: oy-Math.sqrt(Math.max(0,ysq))*sc, label:'Q', col:C.mustard }; })();
      // R' at x≈-0.2: third intersection of secant line PQ with the upper branch
      const rx = -0.2;
      const rysq = rx*rx*rx - 3*rx + 3;
      const rPrime = { px: ox+rx*sc, py: oy-Math.sqrt(Math.max(0,rysq))*sc, label:"R'", col:C.ink };
      // P+Q = reflection of R' across x-axis → lower branch
      const pqDot = { px: ox+rx*sc, py: oy+Math.sqrt(Math.max(0,rysq))*sc, label:'P+Q', col:C.green };
      // Draw secant line through P, R', Q (extended slightly beyond each end)
      const lp = e3(cl((t - 1.1) / 0.6));
      if (lp > 0) {
        K.line(g, pDot.px-15, pDot.py-5, qDot.px+15, qDot.py+5, 2, C.grey, lp, 0, { a: 0.5 });
        // Vertical dashed drop from R' to P+Q showing the reflection step
        g.save();
        g.globalAlpha = lp * 0.5;
        g.setLineDash([4, 4]);
        g.strokeStyle = C.green; g.lineWidth = 2;
        g.beginPath(); g.moveTo(rPrime.px, rPrime.py); g.lineTo(pqDot.px, pqDot.py); g.stroke();
        g.restore();
      }
      [pDot, qDot, rPrime, pqDot].forEach((d, i) => {
        K.blob(g, d.px, d.py, 7, d.col, { a: pp, border: 5 });
        const xOff = (i === 3) ? 44 : (i >= 2) ? 28 : -24;
        K.txt(g, d.label, d.px + xOff, d.py - 8, 20, d.col, { a: pp });
      });
    }
    // Right side explanation
    const ep = e3(cl((t - 1.5) / 0.5));
    K.note(g, 650, 200, 340, 200, C.cobalt, { a: ep, border: 6 });
    K.txt(g, 'Easy forward:', 650, 150, 22, C.ink, { a: ep });
    K.txt(g, 'k · G = Public Key', 650, 182, 26, C.mustard, { a: ep });
    K.line(g, 500, 200, 800, 200, 2, C.grey, ep * 0.4);
    K.txt(g, 'Hard to reverse:', 650, 232, 22, C.ink, { a: ep });
    K.txt(g, 'k from Public Key = ?', 650, 263, 26, C.coral, { a: ep });
    K.txt(g, 'Pollard’s rho: ~√n steps', 650, 292, 20, C.ink, { a: ep });
  };
})();
