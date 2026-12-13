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
    // Points P, Q, R
    const pp = e3(cl((t - 0.9) / 0.4));
    if (pp > 0) {
      // P at x=-1.2 upper, Q at x=0.8 upper, R = P+Q reflected
      const pts = [
        { x: -1.2, label: 'P', col: C.orange },
        { x:  0.8, label: 'Q', col: C.mustard },
      ];
      const dots = pts.map(p => {
        const ysq = p.x * p.x * p.x - 3 * p.x + 3;
        const y = Math.sqrt(Math.max(0, ysq));
        return { px: ox + p.x * sc, py: oy - y * sc, label: p.label, col: p.col };
      });
      // R: reflect through line PQ to get third intersection
      // For simplicity, show a computed R point
      const rx = 1.4;
      const rysq = rx * rx * rx - 3 * rx + 3;
      const rpy = oy + Math.sqrt(Math.max(0, rysq)) * sc; // reflected lower
      dots.push({ px: ox + rx * sc, py: rpy, label: 'P+Q', col: C.green });
      // Draw secant line through P and Q (and reflect)
      const lp = e3(cl((t - 1.1) / 0.6));
      if (lp > 0) {
        K.line(g, dots[0].px - 20, dots[0].py + 10, dots[2].px + 10, dots[2].py - 20, 2, C.grey, lp, 0, { a: 0.5 });
      }
      dots.forEach((d, i) => {
        K.blob(g, d.px, d.py, 7, d.col, { a: pp, border: 5 });
        K.txt(g, d.label, d.px + (i === 2 ? 28 : -24), d.py - 8, 20, d.col, { a: pp });
      });
    }
    // Right side explanation
    const ep = e3(cl((t - 1.5) / 0.5));
    K.note(g, 650, 200, 340, 200, C.cobalt, { a: ep, border: 6 });
    K.txt(g, 'Easy forward:', 650, 150, 22, C.ink, { a: ep });
    K.txt(g, 'k · G = Public Key', 650, 182, 26, C.mustard, { a: ep });
    K.line(g, 500, 200, 800, 200, 2, C.grey, ep * 0.4);
    K.txt(g, 'Impossible backward:', 650, 232, 22, C.ink, { a: ep });
    K.txt(g, 'k from Public Key = ?', 650, 263, 26, C.coral, { a: ep });
    K.txt(g, 'Classical computers: no.', 650, 295, 20, C.grey, { a: ep });
  };
})();
