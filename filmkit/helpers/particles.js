// filmkit helper (opt-in: manifest "helpers": ["particles"]): petals, motes, splash, dust, scraps, glints. Pure in t.
(() => {
  const FK = window.FK, TAU = Math.PI * 2, wrap = (v, lo, n) => lo + (((v - lo) % n) + n) % n;
  const spot = (i, seed, t, [x, y, w, h], vx, vy) => { // particle i drifting inside rect: [x, y, speed, phase, size01]
    const hs = k => FK.hash(i, seed * 10 + k), sp = 0.5 + hs(1);
    return [wrap(x + hs(4) * w + vx * sp * t, x, w), wrap(y + hs(5) * h + vy * sp * t, y, h), sp, hs(2) * TAU, hs(3)];
  };
  FK.petals = (g, t, o = {}) => { // tumbling petals
    const { n = 24, seed = 1, rect = [0, 0, 1920, 1080], fall = 60, wind = 40, size = [6, 12], a = 0.9 } = o;
    const c = o.c || ['#f6c9d6', '#fff0f4'];
    g.save(); g.globalAlpha = a;
    for (let i = 0; i < n; i++) {
      const [x, y, sp, ph, r] = spot(i, seed, t, rect, wind, fall);
      const sz = size[0] + (size[1] - size[0]) * r, flat = 0.3 + 0.5 * Math.abs(Math.cos(t * 1.7 * sp + ph));
      g.fillStyle = c[i % c.length]; g.beginPath();
      g.ellipse(x + 18 * Math.sin(t * 1.3 * sp + ph), y, sz, sz * flat, t * sp + ph, 0, TAU); g.fill();
    }
    g.restore();
  };
  FK.motes = (g, t, o = {}) => { // lighter-blend dust that drifts and twinkles
    const { n = 30, seed = 2, rect = [0, 0, 1920, 1080], vx = 8, vy = -6, size = [1.5, 4], c = '#fff3c4', a = 0.6 } = o;
    g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = c;
    for (let i = 0; i < n; i++) {
      const [x, y, sp, ph, r] = spot(i, seed, t, rect, vx, vy);
      g.globalAlpha = a * (0.5 + 0.5 * Math.sin(t * 2 * sp + ph));
      g.beginPath(); g.arc(x, y, size[0] + (size[1] - size[0]) * r, 0, TAU); g.fill();
    }
    g.restore();
  };
  FK.splash = (g, x, y, t0, t, o = {}) => { // ring(s) + droplet crown; nothing outside [t0, t0+life]
    const { r = 60, squash = 0.28, rings = 2, drops = 10, life = 1.1, c = '#eaf6ff', seed = 1 } = o;
    const q = (t - t0) / life, tau = t - t0, h = (i, k) => FK.hash(i, seed + k);
    if (q <= 0 || q >= 1) return;
    g.save(); g.strokeStyle = c; g.fillStyle = c; g.lineWidth = 3.5 * (1 - q) + 0.8;
    for (let i = 0; i < rings; i++) {
      const k = FK.clamp(q * 1.3 - i * 0.18), e = r * (1 - Math.pow(1 - k, 2.2));
      if (k <= 0 || k >= 1) continue;
      g.globalAlpha = Math.pow(1 - k, 1.3); g.beginPath(); g.ellipse(x, y, e, e * squash, 0, 0, TAU); g.stroke();
    }
    for (let i = 0; i < drops; i++) { // ballistic droplets leaving the rim at hashed angles
      const ang = Math.PI * (0.15 + (0.7 * (i + h(i, 0))) / drops), sp = r * (2.2 + 1.8 * h(i, 3));
      const py = y - Math.sin(ang) * sp * 1.3 * tau + 5 * r * tau * tau - sp * 0.2 * tau;
      if (py > y + 3 && tau > 0.15) continue;
      g.globalAlpha = Math.min(1, (1 - q) * 1.8); g.beginPath();
      g.arc(x + Math.cos(ang) * sp * 0.6 * tau, py, (0.05 + 0.04 * h(i, 7)) * r * (1 - q * 0.5), 0, TAU); g.fill();
    }
    g.restore();
  };
  const dots = {}, dot = c => dots[c] || (dots[c] = (() => { // soft radial blob, c = 'rgba(r,g,b,1)'
    const k = FK.mk(64, 64), x = k.getContext('2d'), r = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    r.addColorStop(0, c); r.addColorStop(0.35, c.replace(/[\d.]+\)$/, '.45)')); r.addColorStop(1, c.replace(/[\d.]+\)$/, '0)'));
    x.fillStyle = r; x.fillRect(0, 0, 64, 64); return k;
  })());
  const hardMotes = FK.motes; // motes({soft: true, n=20, seed=1, vx=14, vy=-9, size=[3,9], c='rgba(r,g,b,1)', a=.7}) = old soft blobs
  FK.motes = (g, t, o = {}) => {
    if (!o.soft) return hardMotes(g, t, o);
    const { n = 20, seed = 1, rect = [0, 0, 1920, 1080], vx = 14, vy = -9, size = [3, 9], c = 'rgba(255,244,200,1)', a = 0.7 } = o;
    const [rx, ry, rw, rh] = rect, H = FK.hash, N = FK.noise;
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const sp = 0.5 + H(i, seed + 2), z = size[0] + (size[1] - size[0]) * H(i, seed + 5);
      const x = ((H(i, seed) * rw + vx * sp * t + N(t * 0.5 + i * 9, i, seed) * 30) % rw + rw) % rw + rx;
      const y = ((H(i, seed + 1) * rh + vy * sp * t + N(t * 0.4 + i * 5, i + 3, seed) * 24) % rh + rh) % rh + ry;
      g.globalAlpha = a * (0.5 + 0.5 * Math.sin(t * 2 + i * 1.9)); g.drawImage(dot(c), x - z, y - z, 2 * z, 2 * z);
    }
    g.restore();
  };
  FK.dust = (g, x, y, t0, t, o = {}) => { // puff born at t0: {n=9, life=.9, spread=60, r0=8, r1=34, c, a=.5, seed=1, up=30}
    const tau = t - t0, { n = 9, life = 0.9, spread = 60, r0 = 8, r1 = 34, c = 'rgba(214,196,160,1)', a = 0.5, seed = 1, up = 30 } = o;
    if (tau < 0 || tau > life) return;
    const k = tau / life, e = 1 - Math.pow(1 - k, 2);
    g.save();
    for (let i = 0; i < n; i++) {
      const ang = (FK.hash(i, seed) - 0.5) * Math.PI * 0.95 - Math.PI / 2, sp = spread * (0.4 + FK.hash(i, seed + 1));
      const r = FK.lerp(r0, r1, e) * (0.7 + 0.6 * FK.hash(i, seed + 2));
      g.globalAlpha = a * (1 - k) * (1 - k * 0.3);
      g.drawImage(dot(c), x + Math.cos(ang) * sp * e * life - r, y + Math.sin(ang) * sp * e * life * 0.55 - up * e - r, 2 * r, 2 * r);
    }
    g.restore();
  };
  FK.scraps = (g, x, y, t0, t, o = {}) => { // tumbling paper scraps: {n=12, life=2.6, v=260, fall=70, wind=40, size=16, c, edge, seed}
    const tau = t - t0, { n = 12, life = 2.6, v = 260, fall = 70, wind = 40, size = 16, c = '#f3eee0', edge = '#cfc6b0', seed = 1 } = o;
    if (tau < 0 || tau > life) return;
    const H = (i, k) => FK.hash(i, seed + k);
    for (let i = 0; i < n; i++) {
      const ang = H(i, 0) * TAU, sp = v * (0.3 + H(i, 1)), kd = 2.2, d = (1 - Math.exp(-kd * tau)) / kd, w = size * (0.6 + H(i, 2));
      const px = x + Math.cos(ang) * sp * d + wind * tau + Math.sin(tau * 2.1 + i) * 14;
      const py = y + Math.sin(ang) * sp * d + fall * tau * (0.6 + H(i, 3)) + Math.cos(tau * 1.7 + i) * 8;
      const rot = H(i, 4) * 6 + tau * (H(i, 5) - 0.5) * 9, fl = Math.cos(tau * (3 + 4 * H(i, 6)) + i);
      g.save(); g.globalAlpha = FK.clamp((life - tau) / 0.5); g.translate(px, py); g.rotate(rot);
        g.scale(1, fl * 0.9 + (fl < 0 ? -0.1 : 0.1));
      g.beginPath(); g.moveTo(-w, -w * 0.6 * H(i, 7)); g.lineTo(w * 0.2, -w * 0.7); g.lineTo(w, -w * 0.1);
      g.lineTo(w * 0.7, w * 0.6); g.lineTo(-w * 0.3, w * 0.5); g.closePath();
      g.fillStyle = c; g.strokeStyle = edge; g.lineWidth = 1.2; g.fill(); g.stroke(); g.restore();
    }
  };
  FK.glints = (g, P, r, t, o = {}) => { // twinkling crosses inside plate rect r {x,y,w,h} (plate px): {n=18, seed=1, size=5, c, a=.8, rate=.8}
    const { n = 18, seed = 1, size = 5, c = '#ffffff', a = 0.8, rate = 0.8 } = o;
    g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = c; g.lineWidth = 1.6;
    for (let i = 0; i < n; i++) {
      const cyc = t * rate * (0.6 + FK.hash(i, seed + 3)) + FK.hash(i, seed + 4) * 10, k = Math.floor(cyc), tw = Math.sin(Math.PI * (cyc - k));
      const x = r.x + FK.hash(i * 31 + k, seed) * r.w, y = r.y + Math.pow(FK.hash(i * 17 + k, seed + 1), 0.8) * r.h;
      const [X, Y] = P.pt(x, y), z = size * (0.4 + 0.6 * (y - r.y) / r.h) * tw;
      g.globalAlpha = a * tw; g.beginPath(); g.moveTo(X - z * 2, Y); g.lineTo(X + z * 2, Y); g.moveTo(X, Y - z * 0.8);
        g.lineTo(X, Y + z * 0.8); g.stroke();
    }
    g.restore();
  };
})();
