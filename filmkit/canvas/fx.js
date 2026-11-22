// filmkit canvas fx: water ripple, petals, motes, splash, blurred (group blur). Pure in t, drawn in the layer.
(() => {
  const FK = window.FK, TAU = Math.PI * 2, wrap = (v, lo, n) => lo + (((v - lo) % n) + n) % n;
  FK.water = (g, P, r, t, o = {}) => { // horizontal strips of the plate region shifted by travelling sines
    const { amp = 2, rowH = 3, speed = 0.4, freq = 0.09 } = o;
    g.save(); g.beginPath(); g.rect(P.x + r.x * P.s, P.y + r.y * P.s, r.w * P.s, r.h * P.s); g.clip();
    for (let j = 0; j < r.h; j += rowH) {
      const y = r.y + j, ph = TAU * (y * freq - t * speed), k = j / r.h;
      const dx = amp * (0.4 + 1.2 * k) * (Math.sin(ph) + 0.5 * Math.sin(ph * 2.3 + 1.7 + t * 2));
      g.drawImage(P.el, r.x, y, r.w, rowH, P.x + (r.x + dx) * P.s, P.y + y * P.s, r.w * P.s, rowH * P.s + 0.6);
    }
    g.restore();
  };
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
  let tmp; // draw anything blurred (a sprite group, a clipped shape): fn(ctx) draws under g's transform; px in layer px
  FK.blurred = (g, px, fn) => {
    if (px < 0.4) return fn(g);
    const { width: cw, height: ch } = g.canvas;
    if (!tmp || tmp.width !== cw || tmp.height !== ch) tmp = FK.mk(cw, ch);
    const x = tmp.getContext('2d'), m = g.getTransform();
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, tmp.width, tmp.height); x.setTransform(m);
    x.save(); fn(x); x.restore(); // no state leaks to the next call or frame
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.filter = `blur(${px * Math.hypot(m.a, m.b)}px)`;
    g.drawImage(tmp, 0, 0); g.restore();
  };
})();
