// kit.js: the drawn look of the abc series. Cream paper, black marker, flat riso-style colour fills printed slightly off the outline.
// Strokes DRAW ON over time (that is the hand-drawn feel); their wobble is fixed per stroke id, never per frame. Text is crisp heavy Inter. Pure in time.
(() => {
  const W = 1080, H = 1350, TAU = Math.PI * 2, hh = FK.hash;
  const C = { ink: '#17181c', paper: '#f2e9d4', orange: '#ff5a1f', cobalt: '#1f43c9', mustard: '#f2c230', green: '#2fb36d', coral: '#ff6f61', forest: '#1d4a38', oxblood: '#7b1e2b', violet: '#6a3fd0', sky: '#8fc4e8', grey: '#8b8576', white: '#fffdf6' };
  const DARK = new Set([C.ink, C.cobalt, C.forest, C.oxblood, C.violet]);
  let PAPER = null;
  function paper() { // cream paper with a faint grid and fibre flecks, baked once
    const c = FK.mk(W, H), g = c.getContext('2d'); g.fillStyle = C.paper; g.fillRect(0, 0, W, H);
    g.strokeStyle = 'rgba(60,90,140,.10)'; g.lineWidth = 2; for (let x = 60; x < W; x += 60) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); } for (let y = 40; y < H; y += 60) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    for (let i = 0; i < 1400; i++) { g.fillStyle = hh(i, 3) > .5 ? 'rgba(120,100,60,.07)' : 'rgba(255,255,255,.35)'; g.fillRect(hh(i, 1) * W, hh(i, 2) * H, 2 + hh(i, 4) * 4, 1 + hh(i, 5) * 2); }
    return c; }
  // a wobbly polyline through pts, drawn up to fraction p of its length. id fixes the wobble. o: {amp, a, cap, dash}
  function stroke(g, pts, w, col, p = 1, id = 0, o = {}) {
    if (p <= 0) return; const amp = o.amp ?? 3.2, d = []; // densify: a point every ~14 px, offset by smooth knot noise (a knot every ~70 px)
    for (let i = 0; i < pts.length - 1; i++) { const [x0, y0] = pts[i], [x1, y1] = pts[i + 1], L = Math.hypot(x1 - x0, y1 - y0) || 1, n = Math.max(1, Math.round(L / 14)), nx = -(y1 - y0) / L, ny = (x1 - x0) / L;
      for (let k = (i ? 1 : 0); k <= n; k++) { const u = k / n, s = (u * L) / 70, a = Math.floor(s), f = s - a, kn = j => (hh(id * 97 + i * 13 + j, 7) - .5) * 2, off = amp * (kn(a) * (1 - f) + kn(a + 1) * f);
        d.push([x0 + (x1 - x0) * u + nx * off, y0 + (y1 - y0) * u + ny * off]); } }
    let tot = 0; const cum = [0]; for (let i = 1; i < d.length; i++) { tot += Math.hypot(d[i][0] - d[i - 1][0], d[i][1] - d[i - 1][1]); cum.push(tot); }
    const lim = tot * Math.min(1, p); g.save(); g.lineCap = o.cap || 'round'; g.lineJoin = 'round'; if (o.dash) g.setLineDash(o.dash);
    for (let pass = 0; pass < (o.one ? 1 : 2); pass++) { g.globalAlpha *= pass ? .5 : (o.a ?? 1); g.strokeStyle = col; g.lineWidth = pass ? w * .6 : w; const sh = pass ? 1.6 : 0;
      g.beginPath(); g.moveTo(d[0][0] + sh, d[0][1] - sh);
      for (let i = 1; i < d.length; i++) { if (cum[i] <= lim) g.lineTo(d[i][0] + sh, d[i][1] - sh); else { const f = (lim - cum[i - 1]) / (cum[i] - cum[i - 1]); g.lineTo(d[i - 1][0] + (d[i][0] - d[i - 1][0]) * f + sh, d[i - 1][1] + (d[i][1] - d[i - 1][1]) * f - sh); break; } }
      g.stroke(); if (!pass) g.globalAlpha = o.a ?? 1; }
    g.restore(); }
  const line = (g, x0, y0, x1, y1, w, col, p = 1, id = 0, o) => stroke(g, [[x0, y0], [x1, y1]], w, col, p, id, o);
  function circ(g, x, y, r, w, col, p = 1, id = 0, o = {}) { const a0 = hh(id, 3) * TAU, pts = []; for (let k = 0; k <= 36; k++) { const a = a0 + (k / 34) * TAU, rr = r * (1 + .03 * Math.sin(a * 2 + id)); pts.push([x + Math.cos(a) * rr * (o.rx || 1), y + Math.sin(a) * rr]); } stroke(g, pts, w, col, p, id, o); }
  function rect(g, x, y, w, h, lw, col, p = 1, id = 0, o) { const x0 = x - w / 2, y0 = y - h / 2, x1 = x + w / 2, y1 = y + h / 2; stroke(g, [[x0 - 6, y0], [x1, y0 + 2], [x1 - 2, y1], [x0, y1 - 2], [x0 + 3, y0 - 8]], lw, col, p, id, o); }
  function arrow(g, x0, y0, x1, y1, w, col, p = 1, id = 0, o) { line(g, x0, y0, x1, y1, w, col, p, id, o); if (p > .85) { const a = Math.atan2(y1 - y0, x1 - x0), L = w * 4, q = Math.min(1, (p - .85) / .15); [2.55, -2.55].forEach((d, k) => line(g, x1, y1, x1 + Math.cos(a + d) * L, y1 + Math.sin(a + d) * L, w, col, q, id + 7 + k, { ...o, amp: 1 })); } }
  const cross = (g, x, y, r, w, col, p = 1, id = 0) => { line(g, x - r, y - r, x + r, y + r, w, col, Math.min(1, p * 2), id, { amp: 2 }); line(g, x + r, y - r, x - r, y + r, w, col, Math.max(0, p * 2 - 1), id + 1, { amp: 2 }); };
  const check = (g, x, y, r, w, col, p = 1, id = 0) => stroke(g, [[x - r, y], [x - r * .25, y + r * .8], [x + r, y - r * .9]], w, col, p, id, { amp: 1.5 });
  // flat colour printed a few px off its hand-drawn outline. o: {rot, sc, a, lw, off, id, r}
  function note(g, x, y, w, h, fill, o = {}) { g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc || 1, o.sc || 1); g.globalAlpha *= o.a ?? 1; const off = o.off ?? 9, r = o.r ?? 14;
    if (fill) { g.fillStyle = fill; g.beginPath(); g.roundRect(-w / 2 + off, -h / 2 + off * .8, w, h, r); g.fill(); }
    rect(g, 0, 0, w, h, o.lw ?? 7, C.ink, 1, o.id ?? 5, { a: 1 }); g.restore(); }
  function blob(g, x, y, r, fill, o = {}) { g.save(); g.globalAlpha *= o.a ?? 1; g.fillStyle = fill; g.beginPath(); g.arc(x + r * .14, y + r * .12, r, 0, TAU); g.fill(); circ(g, x, y, r, o.lw ?? 6, C.ink, 1, o.id ?? 9); g.restore(); }
  // crisp heavy text, baseline at y. o: {al, rot, sc, f, w, a}
  function txt(g, s, x, y, px, col = C.ink, o = {}) { g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc || 1, o.sc || 1); g.font = `${o.w || 900} ${px}px ${o.f || 'Inter, sans-serif'}`; g.textAlign = o.al || 'center'; g.textBaseline = 'alphabetic'; g.globalAlpha *= o.a ?? 1; g.fillStyle = col; g.fillText(s, 0, 0); g.restore(); }
  const ink = col => (DARK.has(col) ? C.white : C.ink);
  function tag(g, s, x, y, w, h, fill, px, o = {}) { g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc || 1, o.sc || 1); g.globalAlpha *= o.a ?? 1; note(g, 0, 0, w, h, fill, o); txt(g, s, 0, px * .36, px, o.tc || ink(fill), { f: o.f }); g.restore(); }
  // marker highlighter sweeping left to right behind text (flat, multiplied onto paper)
  function hl(g, x, y, w, h, col, p = 1, a = .85) { if (p <= 0) return; g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha *= a; g.fillStyle = col; g.fillRect(x - w / 2, y - h / 2, w * Math.min(1, p), h); g.restore(); }
  window.KIT = { W, H, C, TAU, stroke, line, circ, rect, arrow, cross, check, note, blob, txt, tag, hl, ink, bg: () => (PAPER = PAPER || paper()), setT() {} };
})();
