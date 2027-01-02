// filmkit helper (opt-in: manifest "helpers": ["particles"]): petals, motes, splash. Pure in t.
// (dust, scraps: helper "flight")
(() => {
  const FK = window.FK, TAU = Math.PI * 2,
    wrap = (v, lo, n) => lo + (n ? (((v - lo) % n) + n) % n : 0),
    cnt = (v, d, max) => Number.isFinite(v) ? Math.max(0, Math.min(Math.floor(v), max)) : d,
    num = (v, d) => Number.isFinite(v) ? v : d,
    sizes = (v, d) => Array.isArray(v) ? [Math.max(0, num(v[0], d[0])), Math.max(0, num(v[1], d[1]))] : d,
    rects = (v, d) => Array.isArray(v) ? [num(v[0], d[0]), num(v[1], d[1]), num(v[2], d[2]), num(v[3], d[3])] : d;
  const spot = (i, seed, t, [x, y, w, h], vx, vy) => { // particle i drifting inside rect: [x, y, speed, phase, size01]
    const hs = k => FK.hash(i, seed * 10 + k), sp = 0.5 + hs(1);
    return [wrap(x + hs(4) * w + vx * sp * t, x, w), wrap(y + hs(5) * h + vy * sp * t, y, h), sp, hs(2) * TAU, hs(3)];
  };
  FK.petals = (g, t, o = {}) => { // tumbling petals
    o = o && typeof o === 'object' ? o : {};
    const { n = 24, seed = 1, rect = [0, 0, 1920, 1080], fall = 60, wind = 40, size = [6, 12], a = 0.9 } = o;
    const c = o.c || ['#f6c9d6', '#fff0f4'], R = rects(rect, [0, 0, 1920, 1080]), S = sizes(size, [6, 12]),
      T = num(t, 0), F = num(fall, 60), W = num(wind, 40), A = FK.clamp(num(a, 0.9));
    g.save(); g.globalAlpha = A;
    for (let i = 0, m = cnt(n, 24, 1000); i < m; i++) {
      const [x, y, sp, ph, r] = spot(i, seed, T, R, W, F);
      const sz = S[0] + (S[1] - S[0]) * r, flat = 0.3 + 0.5 * Math.abs(Math.cos(T * 1.7 * sp + ph));
      g.fillStyle = c[i % c.length]; g.beginPath();
      g.ellipse(x + 18 * Math.sin(T * 1.3 * sp + ph), y, sz, sz * flat, T * sp + ph, 0, TAU); g.fill();
    }
    g.restore();
  };
  const dots = Object.create(null); // soft mote: radial gradient dot, cached per colour ('rgba(r,g,b,1)')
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
  FK.motes = (g, t, o = {}) => { // lighter-blend dust that drifts and twinkles; soft: true = glowing dots that wander (older look)
    o = o && typeof o === 'object' ? o : {};
    if (o.soft) return softMotes(g, t, o);
    const { n = 30, seed = 2, rect = [0, 0, 1920, 1080], vx = 8, vy = -6, size = [1.5, 4], c = '#fff3c4', a = 0.6 } = o;
    const R = rects(rect, [0, 0, 1920, 1080]), S = sizes(size, [1.5, 4]), T = num(t, 0), VX = num(vx, 8),
      VY = num(vy, -6), A = FK.clamp(num(a, 0.6));
    g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = c;
    for (let i = 0, m = cnt(n, 30, 1000); i < m; i++) {
      const [x, y, sp, ph, r] = spot(i, seed, T, R, VX, VY);
      g.globalAlpha = A * (0.5 + 0.5 * Math.sin(T * 2 * sp + ph));
      g.beginPath(); g.arc(x, y, S[0] + (S[1] - S[0]) * r, 0, TAU); g.fill();
    }
    g.restore();
  };
  const softMotes = (g, t, o) => { // c must be 'rgba(r,g,b,1)'
    const { n = 20, seed = 1, rect = [0, 0, 1920, 1080], vx = 14, vy = -9, size = [3, 9], c = 'rgba(255,244,200,1)', a = 0.7 } = o;
    const R = rects(rect, [0, 0, 1920, 1080]), S = sizes(size, [3, 9]), T = num(t, 0), VX = num(vx, 14),
      VY = num(vy, -9), A = FK.clamp(num(a, 0.7)), C = typeof c === 'string' ? c : 'rgba(255,244,200,1)',
      [rx, ry, rw, rh] = R, H = FK.hash, N = FK.noise;
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0, m = cnt(n, 20, 1000); i < m; i++) {
      const sp = 0.5 + H(i, seed + 2), z = S[0] + (S[1] - S[0]) * H(i, seed + 5);
      const x = wrap(H(i, seed) * rw + VX * sp * T + N(T * 0.5 + i * 9, i, seed) * 30, 0, rw) + rx;
      const y = wrap(H(i, seed + 1) * rh + VY * sp * T + N(T * 0.4 + i * 5, i + 3, seed) * 24, 0, rh) + ry;
      g.globalAlpha = A * (0.5 + 0.5 * Math.sin(T * 2 + i * 1.9)); g.drawImage(dot(C), x - z, y - z, 2 * z, 2 * z);
    }
    g.restore();
  };
  FK.splash = (g, x, y, t0, t, o = {}) => { // ring(s) + droplet crown; nothing outside [t0, t0+life]
    o = o && typeof o === 'object' ? o : {};
    const { r = 60, squash = 0.28, rings = 2, drops = 10, life = 1.1, c = '#eaf6ff', seed = 1 } = o;
    const X = num(x, 0), Y = num(y, 0), T0 = num(t0, 0), T = num(t, 0), R = Math.max(0, num(r, 60)),
      SQ = Math.max(0, num(squash, 0.28));
    const q = (T - T0) / life, tau = T - T0, h = (i, k) => FK.hash(i, seed + k);
    if (!(life > 0) || q <= 0 || q >= 1) return;
    g.save(); g.strokeStyle = c; g.fillStyle = c; g.lineWidth = 3.5 * (1 - q) + 0.8;
    for (let i = 0, m = cnt(rings, 2, 64); i < m; i++) {
      const k = FK.clamp(q * 1.3 - i * 0.18), e = R * (1 - Math.pow(1 - k, 2.2));
      if (k <= 0 || k >= 1) continue;
      g.globalAlpha = Math.pow(1 - k, 1.3); g.beginPath(); g.ellipse(X, Y, e, e * SQ, 0, 0, TAU); g.stroke();
    }
    for (let i = 0, m = cnt(drops, 10, 256); i < m; i++) { // ballistic droplets leaving the rim at hashed angles
      const ang = Math.PI * (0.15 + (0.7 * (i + h(i, 0))) / m), sp = R * (2.2 + 1.8 * h(i, 3));
      const py = Y - Math.sin(ang) * sp * 1.3 * tau + 5 * R * tau * tau - sp * 0.2 * tau;
      if (py > Y + 3 && tau > 0.15) continue;
      g.globalAlpha = Math.min(1, (1 - q) * 1.8); g.beginPath();
      g.arc(X + Math.cos(ang) * sp * 0.6 * tau, py, (0.05 + 0.04 * h(i, 7)) * R * (1 - q * 0.5), 0, TAU); g.fill();
    }
    g.restore();
  };
})();
