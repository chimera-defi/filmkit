// filmkit helper (opt-in: manifest "helpers": ["flight"]): bird along a path, dust puff, tumbling scraps. Pure in t.
(() => {
  const FK = window.FK, TAU = Math.PI * 2, h = FK.hash;
  FK.bird = (g, id, t, path, o = {}) => { // path: t -> [x, y] or [[t, x, y], ...]; flap = manifest cycle frames at fps
    const P = q => (Array.isArray(path) ? FK.spline(path, q) : path(q)), [x0, y0] = P(t), [x1, y1] = P(t + 0.03);
    const [x2, y2] = P(t - 0.03), vx = (x1 - x2) / 0.06, vy = (y1 - y2) / 0.06, a = FK.need(id), n = a.frames.length;
    const right = Math.abs(vx) < 6 ? (o.dir || 'right') === 'right' : vx > 0,
      flip = right !== ((a.m.faces || 'right') === 'right');
    const rot = FK.clamp(Math.atan2(vy * (right ? 1 : -1), Math.abs(vx) + 60) * (o.bank ?? 0.6), -0.5, 0.5);
    const y = y0 + Math.sin(t * TAU * 1.6 + (o.phase || 0) * 3) * (o.bob ?? 3);
    const frame = (((Math.floor(t * (o.fps ?? a.m.fps ?? 12) + (o.phase || 0) + 1e-6)) % n) + n) % n;
    FK.sprite(g, id, x0, y, { ...o, frame, rot, flip });
    return { x: x0, y, vx, vy, rot, flip };
  };
  const dots = Object.create(null); // soft radial dot per colour, cached as canvas
  const dot = c => dots[c] || (dots[c] = (() => {
    const k = FK.mk(64, 64), x = k.getContext('2d');
    x.fillStyle = '#000'; x.fillStyle = c;
    const css = typeof x.fillStyle === 'string' ? x.fillStyle.trim() : c.trim();
    let m = /^#([0-9a-f]{3,8})$/i.exec(css), p;
    if (m) {
      let h = m[1]; if (h.length < 5) h = [...h].map(d => d + d).join('');
      if (h.length === 6) h += 'ff';
      if (h.length === 8) p = [0, 2, 4, 6].map((i, j) => j === 3 ? parseInt(h.slice(i, i + 2), 16) / 255 : parseInt(h.slice(i, i + 2), 16));
    } else if ((m = /^rgba?\(([^)]+)\)$/i.exec(css))) {
      const v = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
      if (v.length >= 3 && v.length <= 4 && v.slice(0, 3).every(Number.isFinite)) p = [v[0], v[1], v[2], v.length > 3 ? v[3] : 1];
    }
    const stop = (a, fallback) => p ? `rgba(${p[0]},${p[1]},${p[2]},${+(p[3] * a).toFixed(3)})` : fallback;
    const r = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    r.addColorStop(0, stop(1, c)); r.addColorStop(0.35, stop(0.45, c.replace(/[\d.]+\)$/, '.45)')));
    r.addColorStop(1, stop(0, c.replace(/[\d.]+\)$/, '0)')));
    x.fillStyle = r; x.fillRect(0, 0, 64, 64); return k;
  })());
  FK.dust = (g, x, y, t0, t, o = {}) => { // puff born at t0 at (x, y)
    const tau = t - t0, { n = 9, life = 0.9, spread = 60, r0 = 8, r1 = 34, c = 'rgba(214,196,160,1)', a = 0.5,
      seed = 1, up = 30 } = o;
    if (!(life > 0) || !(tau >= 0) || tau >= life || !Number.isFinite(n) || n <= 0) return;
    const count = Math.min(n, 1000), k = tau / life, e = 1 - Math.pow(1 - k, 2);
    for (let i = 0; i < count; i++) {
      const ang = (h(i, seed) - 0.5) * Math.PI * 0.95 - Math.PI / 2, sp = spread * (0.4 + h(i, seed + 1));
      const r = FK.lerp(r0, r1, e) * (0.7 + 0.6 * h(i, seed + 2));
      g.save(); g.globalAlpha = a * (1 - k) * (1 - k * 0.3);
      g.drawImage(dot(c), x + Math.cos(ang) * sp * e * life - r,
        y + Math.sin(ang) * sp * e * life * 0.55 - up * e - r, 2 * r, 2 * r);
      g.restore();
    }
  };
  FK.scraps = (g, x, y, t0, t, o = {}) => { // tumbling paper scraps thrown from (x, y) at t0
    const tau = t - t0, { n = 12, life = 2.6, v = 260, fall = 70, wind = 40, size = 16, c = '#f3eee0',
      edge = '#cfc6b0', seed = 1 } = o;
    if (!(life > 0) || !(tau >= 0) || tau >= life || !Number.isFinite(n) || n <= 0) return;
    const count = Math.min(n, 1000);
    for (let i = 0; i < count; i++) {
      const ang = h(i, seed) * TAU, sp = v * (0.3 + h(i, seed + 1)), d = (1 - Math.exp(-2.2 * tau)) / 2.2,
        w = size * (0.6 + h(i, seed + 2));
      const px = x + Math.cos(ang) * sp * d + wind * tau + Math.sin(tau * 2.1 + i) * 14;
      const py = y + Math.sin(ang) * sp * d + fall * tau * (0.6 + h(i, seed + 3)) + Math.cos(tau * 1.7 + i) * 8;
      const fl = Math.cos(tau * (3 + 4 * h(i, seed + 6)) + i);
      g.save(); g.globalAlpha = FK.clamp((life - tau) / 0.5); g.translate(px, py);
      g.rotate(h(i, seed + 4) * 6 + tau * (h(i, seed + 5) - 0.5) * 9); g.scale(1, fl * 0.9 + (fl < 0 ? -0.1 : 0.1));
      g.beginPath(); g.moveTo(-w, -w * 0.6 * h(i, seed + 7)); g.lineTo(w * 0.2, -w * 0.7); g.lineTo(w, -w * 0.1);
      g.lineTo(w * 0.7, w * 0.6); g.lineTo(-w * 0.3, w * 0.5); g.closePath();
      g.fillStyle = c; g.strokeStyle = edge; g.lineWidth = 1.2; g.fill(); g.stroke(); g.restore();
    }
  };
})();
