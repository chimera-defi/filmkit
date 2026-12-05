// MAPFOLD map: one engraved map, ink over it, no voice (pace model; number cues are seconds).
// Film-local elements: dot (first ink dot), storm (hatched front), bridge/roofs (ink marks), iris (opens from the lantern glow).
(() => {
  const V = FK.vox_, INK = '#1D1C20', HATCH = '#27356B', cl = FK.clamp, sm = u => u * u * (3 - 2 * u);
  // brighten the engraving: lift the greys to warm paper, tint butter-cream (drawn straight after the map, under the ink)
  let _map; const _cur = V.map; const _def = { configurable: true, get: () => _map, set: fn => { _map = (...a) => { const M = fn(...a), d = M.draw;
    M.draw = (g, c) => { d(g, c); g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = '#6e5e38'; g.fillRect(0, 0, FK.W, FK.H);
      g.globalCompositeOperation = 'multiply'; g.fillStyle = '#FFE9A8'; g.fillRect(0, 0, FK.W, FK.H); g.restore(); }; return M; }; } }; Object.defineProperty(V, 'map', _def); if (_cur) V.map = _cur;
  V.elements.dot = (g, e, f, c) => {
    const [x, y] = c.s(e.lon, e.lat);
    g.save(); g.fillStyle = INK; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); g.restore();
  };
  V.elements.bridge = (g, e, f, c) => { // two rails and a few planks across the channel
    const [x, y] = c.s(e.lon, e.lat), u = cl((f - e.at) / 8), h = 62 * c.z / 0.6 * u;
    g.save(); g.strokeStyle = INK; g.lineWidth = 4.5; g.lineCap = 'round';
    for (const dx of [-17, 17]) { g.beginPath(); g.moveTo(x + dx, y - h); g.lineTo(x + dx, y + h); g.stroke(); }
    g.lineWidth = 3; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(x - 17, y + i * h / 3.4); g.lineTo(x + 17, y + i * h / 3.4); g.stroke(); }
    g.restore();
  };
  V.elements.roofs = (g, e, f, c) => { // three little engraved gables
    const [x0, y0] = c.s(e.lon, e.lat), u = cl((f - e.at) / 10);
    g.save(); g.strokeStyle = INK; g.lineWidth = 4; g.lineJoin = 'round'; g.globalAlpha = u; g.fillStyle = '#F7F0DC';
    [[-84, -22, 1], [-30, -50, .9], [70, -26, 1.15], [78, 40, 1.05], [-78, 44, 1.25]].forEach(([dx, dy, s]) => {
      const x = x0 + dx * 1.2, y = y0 + dy * 1.2, w = 30 * s, h = 30 * s;
      g.beginPath(); g.moveTo(x - w, y + h * .5); g.lineTo(x, y - h); g.lineTo(x + w, y + h * .5); g.lineTo(x + w, y + h * 1.1); g.lineTo(x - w, y + h * 1.1); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(x - w, y + h * .5); g.lineTo(x + w, y + h * .5); g.stroke();
    });
    g.restore();
  };
  // storm: everything east of a slanted front is hatched; the front creeps west from off the map and stops at lon 13.5 (top), well short of the lake
  V.elements.storm = (g, e, f, c) => {
    const u = sm(cl((f - e.at) / 44)), L = FK.lerp(27, 13.2, u), sl = 0.32, P = (lon, lat) => c.s(lon, lat);
    const edge = lat => L + sl * (24 - lat) + 0.35 * Math.sin(lat * 1.7 + f * 0.12);
    const lats = []; for (let la = -2; la <= 36; la += 0.5) lats.push(la);
    g.save(); g.beginPath();
    lats.forEach((la, i) => { const [x, y] = P(edge(la), la); i ? g.lineTo(x, y) : g.moveTo(x, y); });
    g.lineTo(...P(60, 36)); g.lineTo(...P(60, -2)); g.closePath();
    g.save(); g.clip(); g.strokeStyle = HATCH; g.lineWidth = 4; g.globalAlpha = .82; g.lineCap = 'round';
    const W = FK.W, H = FK.H, sp = 22; g.beginPath();
    for (let d = -H; d < W + H; d += sp) { g.moveTo(d + ((d / sp) % 2) * 0, 0); g.lineTo(d - H * .8, H); }
    g.stroke();
    g.globalAlpha = .2; g.fillStyle = '#4A68C8'; g.fill(); g.restore();
    // scalloped leading edge
    g.strokeStyle = INK; g.lineWidth = 6; g.lineJoin = 'round'; g.beginPath();
    lats.forEach((la, i) => { const [x, y] = P(edge(la) + 0.25 * Math.sin(la * 9), la); i ? g.lineTo(x, y) : g.moveTo(x, y); });
    g.stroke(); g.restore();
  };
  V.elements.iris = (g, e, f, c) => { // dark opening onto the lantern glow dot, then the paper
    const [x, y] = c.s(e.lon, e.lat), u = cl((f - 2) / 10), r = 14 + sm(u) * sm(u) * 1500;
    if (f > 12) return;
    const gr = g.createRadialGradient(x, y, r * 0.78, x, y, r + 40);
    gr.addColorStop(0, 'rgba(32,22,14,0)'); gr.addColorStop(1, 'rgba(32,22,14,0.97)');
    g.save(); g.fillStyle = gr; g.fillRect(0, 0, FK.W, FK.H);
    const a = 1 - cl((f - 3) / 7); // glow, handing over to the ink dot
    if (a > 0) {
      const R = 70 + 40 * (1 - a), gl = g.createRadialGradient(x, y, 0, x, y, R);
      gl.addColorStop(0, `rgba(255,252,232,${a})`); gl.addColorStop(.18, `rgba(255,226,140,${a})`); gl.addColorStop(1, 'rgba(255,190,70,0)');
      g.fillStyle = gl; g.fillRect(x - R, y - R, 2 * R, 2 * R);
    }
    g.restore();
  };
})();
FK.vox({ extras: true });
