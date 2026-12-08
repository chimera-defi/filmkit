// kit.js: the look of the film, shared by every scene. Same family as the praised tools_v2 wall: brushed dark steel, flat saturated die-cut cards with a cream
// border and a hard offset shadow, heavy white type, orange numerals. No blur glows, no gradient orbs, no wobble. 1080x1350 logical px (4:5).
// Everything is a pure function of time (FK.hash / FK.noise only).
(() => {
  const W = 1080, H = 1350, TAU = Math.PI * 2, hh = FK.hash;
  const C = { ink: '#0e0f12', orange: '#ff5a1f', bone: '#efe9dc', brass: '#c8a24a', forest: '#1d4a38', oxblood: '#7b1e2b', cobalt: '#1f43c9', chalk: '#d9dde2', mustard: '#f2c230', coral: '#ff6f61', white: '#f4f1ea', steel: '#1a1b1f', green: '#2fb36d' };
  const DARK = new Set([C.ink, C.forest, C.oxblood, C.cobalt, C.steel]);
  let STEEL = null;
  function steel() { // brushed steel, baked once
    const c = FK.mk(W, H), g = c.getContext('2d'); g.fillStyle = C.steel; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 1700; i++) { const y = hh(i, 1) * H, x = hh(i, 2) * W, l = 120 + hh(i, 3) * 700, a = .015 + .05 * hh(i, 4);
      g.strokeStyle = hh(i, 5) > .5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a * 2})`; g.lineWidth = 1 + hh(i, 6) * 1.5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y); g.stroke(); }
    const v = g.createRadialGradient(W / 2, 520, 300, W / 2, 520, 1000); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.55)'); g.fillStyle = v; g.fillRect(0, 0, W, H); return c; }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  // a die-cut card centred on x,y: hard shadow, cream border, flat colour, one soft sheen band. o: {rot, sc, r, border, a, sh}
  function card(g, x, y, w, h, col = C.cobalt, o = {}) {
    const b = o.border ?? 16, r = o.r ?? 26; g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc || 1, o.sc || 1); g.globalAlpha *= o.a ?? 1;
    if (o.sh !== 0) { g.fillStyle = 'rgba(0,0,0,.5)'; rr(g, -w / 2 - b + 12, -h / 2 - b + 16, w + 2 * b, h + 2 * b, r + b); g.fill(); }
    if (b > 0) { g.fillStyle = o.bc || '#f7f4ec'; rr(g, -w / 2 - b, -h / 2 - b, w + 2 * b, h + 2 * b, r + b); g.fill(); }
    g.fillStyle = col; rr(g, -w / 2, -h / 2, w, h, r); g.fill();
    g.save(); rr(g, -w / 2, -h / 2, w, h, r); g.clip(); const q = g.createLinearGradient(0, -h / 2, 0, h / 2); q.addColorStop(0, 'rgba(255,255,255,.26)'); q.addColorStop(.5, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(0,0,0,.16)'); g.fillStyle = q; g.fillRect(-w / 2, -h / 2, w, h); g.restore();
    g.restore(); }
  // crisp heavy text, baseline at y. o: {al, col, rot, sc, f (font family), w (weight), sh (drop shadow, default on dark-safe), it}
  function txt(g, s, x, y, px, col = C.white, o = {}) {
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc || 1, o.sc || 1); g.font = `${o.it ? 'italic ' : ''}${o.w || 900} ${px}px ${o.f || 'Inter, sans-serif'}`; g.textAlign = o.al || 'center'; g.textBaseline = 'alphabetic';
    if (o.sh !== false) { g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 0; g.shadowOffsetX = px * .04; g.shadowOffsetY = px * .06; }
    g.fillStyle = col; g.globalAlpha *= o.a ?? 1; g.fillText(s, 0, 0); g.restore(); }
  const ink = col => (DARK.has(col) ? C.white : C.ink);
  // a card with a centred label: label(g, 'text', x, y, w, h, colour, px, o)
  function tag(g, s, x, y, w, h, col, px, o = {}) { card(g, x, y, w, h, col, o); g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc || 1, o.sc || 1); txt(g, s, 0, px * .36, px, o.tc || ink(col), { sh: false, f: o.f }); g.restore(); }
  function line(g, x0, y0, x1, y1, w, col, o = {}) { g.save(); g.globalAlpha *= o.a ?? 1; g.strokeStyle = col; g.lineWidth = w; g.lineCap = o.cap || 'round'; if (o.dash) g.setLineDash(o.dash); g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); g.restore(); }
  function dot(g, x, y, r, col, o = {}) { g.save(); g.globalAlpha *= o.a ?? 1; if (o.sh !== 0) { g.fillStyle = 'rgba(0,0,0,.45)'; g.beginPath(); g.arc(x + r * .18, y + r * .24, r, 0, TAU); g.fill(); } g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); g.restore(); }
  function ring(g, x, y, r, w, col, a = 1) { g.save(); g.globalAlpha *= a; g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.arc(x, y, r, 0, TAU); g.stroke(); g.restore(); }
  function arrow(g, x0, y0, x1, y1, w, col, o = {}) { line(g, x0, y0, x1, y1, w, col, o); const a = Math.atan2(y1 - y0, x1 - x0), L = w * 3.2; g.save(); g.globalAlpha *= o.a ?? 1; g.fillStyle = col; g.beginPath(); g.moveTo(x1 + Math.cos(a) * L * .4, y1 + Math.sin(a) * L * .4);
    g.lineTo(x1 + Math.cos(a + 2.5) * L, y1 + Math.sin(a + 2.5) * L); g.lineTo(x1 + Math.cos(a - 2.5) * L, y1 + Math.sin(a - 2.5) * L); g.closePath(); g.fill(); g.restore(); }
  window.KIT = { W, H, C, TAU, card, txt, tag, line, dot, ring, arrow, ink, bg: () => (STEEL = STEEL || steel()), setT() {} };
})();
