// kit.js: dark brushed-steel – adapted for 854×480 (16:9 480p)
(() => {
  const W = 854, H = 480, TAU = Math.PI * 2, hh = FK.hash;
  const C = {
    ink: '#f4f1ea', dark: '#0e0f12', paper: '#efe9dc',
    orange: '#ff5a1f', cobalt: '#1f43c9', mustard: '#f2c230',
    green: '#2fb36d', coral: '#ff6f61', forest: '#1d4a38',
    oxblood: '#7b1e2b', violet: '#6a3fd0', sky: '#8fc4e8',
    grey: '#9a968c', white: '#f7f4ec', steel: '#1a1b1f'
  };
  const LIGHT = new Set([C.paper, C.white, C.mustard, C.sky, C.coral, C.green, C.orange, C.ink, C.grey]);
  const LIFT = { [C.cobalt]: '#7f9bff', [C.violet]: '#a98bff', [C.forest]: '#58c08f', [C.oxblood]: '#e0707e' };
  let STEEL = null, SURF = [];
  function steel() {
    const c = FK.mk(W, H), g = c.getContext('2d');
    g.fillStyle = C.steel; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 2000; i++) {
      const y = hh(i, 1) * H, x = hh(i, 2) * W, l = 60 + hh(i, 3) * 400, a = .015 + .05 * hh(i, 4);
      g.strokeStyle = hh(i, 5) > .5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a * 2})`;
      g.lineWidth = 1 + hh(i, 6) * 1.5;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y); g.stroke();
    }
    const v = g.createRadialGradient(W / 2, H * 0.4, 100, W / 2, H * 0.4, 600);
    v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.55)');
    g.fillStyle = v; g.fillRect(0, 0, W, H);
    return c;
  }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  function stroke(g, pts, w, col, p = 1, id = 0, o = {}) {
    if (p <= 0) return;
    let tot = 0;
    for (let i = 1; i < pts.length; i++) tot += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    let lim = tot * Math.min(1, p);
    g.save(); g.globalAlpha *= o.a ?? 1; g.lineCap = o.cap || 'round'; g.lineJoin = 'round';
    g.strokeStyle = LIFT[col] || col; g.lineWidth = w;
    if (o.dash) g.setLineDash(o.dash);
    g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      if (L <= lim) { g.lineTo(pts[i][0], pts[i][1]); lim -= L; }
      else {
        const f = lim / L;
        g.lineTo(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f);
        break;
      }
    }
    g.stroke(); g.restore();
  }
  const line = (g, x0, y0, x1, y1, w, col, p = 1, id = 0, o) => stroke(g, [[x0, y0], [x1, y1]], w, col, p, id, o);
  function arrow(g, x0, y0, x1, y1, w, col, p = 1, id = 0, o) {
    line(g, x0, y0, x1, y1, w, col, p, id, o);
    if (p > .85) {
      const a = Math.atan2(y1 - y0, x1 - x0), L = w * 3.6, q = Math.min(1, (p - .85) / .15);
      [2.55, -2.55].forEach((d, k) => line(g, x1, y1, x1 + Math.cos(a + d) * L, y1 + Math.sin(a + d) * L, w, col, q, id + 7 + k, o));
    }
  }
  const cross = (g, x, y, r, w, col, p = 1, id = 0) => {
    line(g, x - r, y - r, x + r, y + r, w, col, Math.min(1, p * 2), id);
    line(g, x + r, y - r, x - r, y + r, w, col, Math.max(0, p * 2 - 1), id + 1);
  };
  function ring(g, x, y, r, w, col, a = 1, dash = null) {
    g.save(); g.globalAlpha *= a; g.strokeStyle = LIFT[col] || col; g.lineWidth = w;
    if (dash) g.setLineDash(dash);
    g.beginPath(); g.arc(x, y, r, 0, TAU); g.stroke(); g.restore();
  }
  function note(g, x, y, w, h, fill, o = {}) {
    const r = o.r ?? 14, b = fill ? (o.border ?? 7) : 0, rot = o.rot || 0, sc = o.sc || 1;
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc); g.globalAlpha *= o.a ?? 1;
    if (fill) {
      g.fillStyle = 'rgba(0,0,0,.5)';
      rr(g, -w / 2 - b + 7, -h / 2 - b + 9, w + 2 * b, h + 2 * b, r + b); g.fill();
      g.fillStyle = o.bc || '#f7f4ec';
      rr(g, -w / 2 - b, -h / 2 - b, w + 2 * b, h + 2 * b, r + b); g.fill();
      g.fillStyle = fill;
      rr(g, -w / 2, -h / 2, w, h, r); g.fill();
      if (LIGHT.has(fill)) SURF.push([x - w * sc / 2, y - h * sc / 2, x + w * sc / 2, y + h * sc / 2]);
    } else {
      g.strokeStyle = o.bc || C.ink; g.lineWidth = o.lw ?? 5;
      rr(g, -w / 2, -h / 2, w, h, r); g.stroke();
    }
    g.restore();
  }
  function blob(g, x, y, r, fill, o = {}) {
    g.save(); g.globalAlpha *= o.a ?? 1;
    const b = o.border ?? 7;
    g.fillStyle = 'rgba(0,0,0,.5)'; g.beginPath(); g.arc(x + 7, y + 9, r + b, 0, TAU); g.fill();
    g.fillStyle = o.bc || '#f7f4ec'; g.beginPath(); g.arc(x, y, r + b, 0, TAU); g.fill();
    g.fillStyle = fill; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
    g.restore();
    if (LIGHT.has(fill)) SURF.push([x - r * .7, y - r * .7, x + r * .7, y + r * .7]);
  }
  function txt(g, s, x, y, px, col = C.ink, o = {}) {
    const on = SURF.some(([a, b, c, d]) => x >= a && x <= c && y - px * .3 >= b && y - px * .3 <= d);
    if (col === C.ink && on) col = C.dark; else if (!on && LIFT[col]) col = LIFT[col];
    const drawPx = Math.max(px, o.minPx ?? 27);
    let sx = 1;
    if (drawPx > px) {
      g.save(); g.font = `${o.w || 900} ${px}px ${o.f || 'Inter, sans-serif'}`; const w0 = g.measureText(s).width;
      g.font = `${o.w || 900} ${drawPx}px ${o.f || 'Inter, sans-serif'}`; const w1 = g.measureText(s).width; g.restore();
      if (w1 > 0) sx = w0 / w1;
    }
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale((o.sc || 1) * sx, o.sc || 1);
    g.font = `${o.w || 900} ${drawPx}px ${o.f || 'Inter, sans-serif'}`;
    g.textAlign = o.al || 'center'; g.textBaseline = 'alphabetic';
    g.globalAlpha *= o.a ?? 1; g.fillStyle = col; g.fillText(s, 0, 0);
    g.restore();
  }
  const ink = col => (LIGHT.has(col) ? C.dark : C.white);
  function tag(g, s, x, y, w, h, fill, px, o = {}) {
    note(g, x, y, w, h, fill, o);
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc || 1, o.sc || 1); g.globalAlpha *= o.a ?? 1;
    const c = o.tc || (fill ? ink(fill) : C.ink);
    const sv = SURF; SURF = [];
    txt(g, s, 0, Math.max(px, 27) * .36, px, c, { f: o.f, w: o.w });
    SURF = sv; g.restore();
  }
  function dust(g, t, n = 48) {
    for (let i = 0; i < n; i++) {
      const x = (hh(i, 1) * W + t * (22 + hh(i, 3) * 38)) % W;
      const y = 20 + hh(i, 2) * (H - 60);
      g.fillStyle = 'rgba(244,241,234,.12)';
      g.fillRect(x, y, 3, 3);
    }
  }
  window.KIT = { W, H, C, TAU, stroke, line, arrow, cross, ring, note, blob, txt, tag, ink, dust, bg: () => (STEEL = STEEL || steel()), setT() { SURF = []; } };
})();
