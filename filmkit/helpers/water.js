// filmkit helper (opt-in: "water"): FK.surf = {ring, crown, wake, floater, glints}. Water-plane effects, pure in t.
// x, y live in whatever space g is in (draw inside the plate transform to stay glued to the water).
(() => {
  const FK = window.FK, E = Math.PI * 2, SQ = 0.28, h = FK.hash;
  const cnt = (v, d, max) => Number.isFinite(v) ? Math.max(0, Math.min(Math.floor(v), max)) : d; // bounded loop count
  const ell = (g, x, y, rx, ry, dy, col, mode, a, lw) => { // one stroked ellipse
    g.save(); g.globalCompositeOperation = mode; g.globalAlpha = a; g.strokeStyle = col; g.lineWidth = lw;
    g.lineCap = 'round';
    g.beginPath(); g.ellipse(x, y + dy, rx, ry, 0, 0, E); g.stroke(); g.restore();
  };
  // n expanding ellipses: light stroke 'screen', dark stroke 'multiply' 2 px below
  const ring = (g, x, y, t0, t, o = {}) => {
    const { r0 = 6, r1 = 70, life = 1.6, n = 3, gap = 0.22, lw = 2.2, a = 1.25, sq = SQ, c = '#e4eeff',
      d = '#222c66' } = o;
    if (!(life > 0)) return;
    for (let i = 0, m = cnt(n, 3, 64); i < m; i++) {
      const q = (t - t0 - i * gap) / life; if (q <= 0 || q >= 1) continue;
      const r = r0 + (r1 - r0) * (1 - Math.pow(1 - q, 2.2)) * (1 - 0.12 * i), f = Math.pow(1 - q,
        1.3) * a * (1 - 0.22 * i), w = lw * (1.15 - 0.6 * q);
      ell(g, x, y, r, r * sq, 2, d, 'multiply', f * 0.75, w * 1.3); ell(g, x, y, r, r * sq, 0, c, 'screen', f, w);
    }
  };
  const crown = (g, x, y, t0, t, o = {}) => { // centre column + ballistic droplets (they go up) + closing foot pit
    const { s = 1, n = 8, life = 0.9, seed = 1, c = '#f2f8ff', e = '#5a78b8', col = 1 } = o, tau = t - t0,
      f = 1 - tau / life, ct = 0.38;
    if (tau <= 0 || tau >= life) return;
    if (tau < ct && col > 0) {
      const k = Math.sin(Math.PI * tau / ct), hh = 54 * s * col * k * (0.8 + 0.4 * h(0, seed)),
        w = 9 * s * (1 - 0.35 * k) + 2;
      g.save(); g.fillStyle = c; g.strokeStyle = e; g.globalAlpha = 0.9 * (1 - tau / ct * 0.4); g.lineWidth = 1.2;
      g.beginPath(); g.moveTo(x - w, y); g.quadraticCurveTo(x - w * 0.8, y - hh, x, y - hh - 6 * s);
      g.quadraticCurveTo(x + w * 0.8, y - hh, x + w, y); g.closePath(); g.fill(); g.stroke(); g.restore();
    }
    for (let i = 0, m = cnt(n, 8, 64); i < m; i++) {
      const a = -Math.PI * (0.12 + 0.76 * (i + 0.5 * h(i, seed)) / m), sp = (150 + 120 * h(i, seed + 3)) * s;
      const vx = Math.cos(a) * sp * 0.8, vy = Math.sin(a) * sp * 1.4 - 40 * s, px = x + vx * tau,
        py = y + vy * tau + 520 * s * tau * tau;
      if (py > y + 4 && tau > 0.15) continue;
      const r = (2.2 + 2.4 * h(i, seed + 7)) * s * (0.6 + 0.4 * f), sx = vx * 0.035, sy = (vy + 1040 * s * tau) * 0.035;
      g.save(); g.globalAlpha = Math.min(1, f * 1.6); g.lineCap = 'round';
      for (const [col2, w] of [[e, 1.7], [c, 1.1]]) {
        g.strokeStyle = col2; g.lineWidth = r * w; g.beginPath(); g.moveTo(px - sx, py - sy); g.lineTo(px, py);
        g.stroke();
      }
      g.restore();
    }
    g.save(); g.globalAlpha = 0.35 * f; g.globalCompositeOperation = 'multiply'; g.fillStyle = '#222c66'; g.beginPath();
    g.ellipse(x, y + 1, 16 * s * (1 + tau), 16 * s * SQ * (1 + tau), 0, 0, E); g.fill(); g.restore();
  };
  const wake = (g, path, t, o = {}) => { // V of fading arms behind a mover; path(tau) -> [x, y] water point under it
    const { t0 = -1e9, t1 = 1e9, step = 0.05, life = 1.1, w0 = 6, w1 = 46, sq = SQ, spread = 1.1, a = 1.5 } = o;
    if (!(life > 0) || !(step > 0)) return;
    const k0 = Math.ceil((t - life) / step), k1 = Math.floor(t / step),
      grow = q => w0 + (w1 - w0) * (1 - Math.pow(1 - q, 1.7));
    if (!Number.isSafeInteger(k0) || !Number.isSafeInteger(k1) || k1 - k0 > 4096) return;
    const arm = (tau, sg) => {
      const q = (t - tau) / life, w = grow(q), [px, py] = path(tau), dir = path(tau + 0.04)[0] >= px ? 1 : -1;
      return [px - dir * w * 0.5, py + sg * w * sq * spread, Math.pow(1 - q, 1.25) * a];
    };
    for (const sg of [-1, 1]) for (let k = k0; k < k1; k++) {
      const ta = k * step, tb = ta + step; if (ta < t0 || tb > t1 || (t - ta) / life >= 1) continue;
      const A = arm(ta, sg), B = arm(tb, sg), wa = 1.6 * Math.sin(ta * 53 + sg), wb = 1.6 * Math.sin(tb * 53 + sg),
        f = Math.min(1, A[2]);
      g.save(); g.lineCap = 'round';
      for (const [mode, col, al, lw, dy] of [['multiply', '#222c66', f * 0.55, 2.2, 2], ['screen', '#e4eeff', f,
        1.5 * (0.4 + f), 0]]) {
        g.globalCompositeOperation = mode; g.strokeStyle = col; g.globalAlpha = al; g.lineWidth = lw;
        g.beginPath(); g.moveTo(A[0], A[1] + wa + dy); g.lineTo(B[0], B[1] + wb + dy); g.stroke();
      }
      g.restore();
    }
    for (let k = k0; k <= k1; k++) { // rings left on the centre line
      const tau = k * step, q = (t - tau) / life; if (k % 6 || tau < t0 || tau > t1 || q <= 0 || q >= 1) continue;
      const [px, py] = path(tau), w = grow(q), f = Math.pow(1 - q, 1.3) * a;
      ell(g, px, py, w * 0.5, w * 0.5 * sq, 2, '#222c66', 'multiply', f * 0.45, 2);
      ell(g, px, py, w * 0.5, w * 0.5 * sq, 0, '#e4eeff', 'screen', f * 0.8, 1.4);
    }
  };
  // cycle frame clipped at a waterline: bobs, twitches, reflection, sheds rings
  const floater = (g, id, x, y, t, o = {}) => {
    const { s = 0.3, frame = 1, alt = 3, wl = 50, flip = false, ph = 0, until = 1e9, ringT = 1.3, ringR = 52,
      a = 1 } = o, wy = y + wl * s;
    const first = Math.floor((t - 1.7) / ringT) - 1, last = Math.floor(t / ringT);
    const rings = Number.isFinite(ringT) && ringT > 0 && Number.isSafeInteger(first) && Number.isSafeInteger(last);
    for (let k = Math.max(first, last - 63); rings && k <= last; k++) {
      const t0 = k * ringT + ph * ringT; if (t0 >= until || t0 > t) continue;
      ring(g, x, wy - 1, t0, t, { r0: 5 * s / 0.3, r1: ringR * s / 0.3 * 1.25, life: 1.7, n: 2, gap: 0.3,
        a: 0.9 * a, lw: 1.5 });
    }
    if (t >= until) return;
    const bob = 1.1 * Math.sin(E * t / 2.6 + ph * 6) * s / 0.3, tilt = 0.03 * Math.sin(E * t / 3.1 + ph * 4);
    const nf = FK.need(id).frames.length, fi = v => Number.isFinite(v) ? Math.max(0, Math.min(Math.trunc(v), nf - 1)) : 0;
    const fr = Math.floor((t * 6 + ph * 20) % 24) === 0 ? fi(alt) : fi(frame);
    g.save(); g.beginPath(); g.rect(x - 400 * s, y - 400 * s, 800 * s, wl * s + 400 * s); g.clip();
    FK.sprite(g, id, x, y + bob, { s, frame: fr, flip, rot: tilt, a }); g.restore();
    g.save(); g.beginPath(); g.rect(x - 400 * s, wy, 800 * s, 300 * s); g.clip(); g.translate(0, 2 * wy);
    g.scale(1, -1);
    FK.sprite(g, id, x, y + bob, { s, frame: fr, flip, rot: -tilt, a: 0.22 * a }); g.restore();
    g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = 0.45 * a; g.fillStyle = '#26306a'; g.beginPath();
    g.ellipse(x + 2 * s, wy + 1, 120 * s, 12 * s, 0, 0, E); g.fill(); g.restore();
    ell(g, x, wy + bob * 0.3, 112 * s, 9 * s, 0, '#e4eeff', 'screen', 0.55 * a, 1.2);
  };
  const glints = (g, P, r, t, o = {}) => { // twinkling sparkles in plate rect r = {x, y, w, h} (image px)
    const { n = 18, seed = 1, size = 5, c = '#ffffff', a = 0.8, rate = 0.8 } = o;
    g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = c; g.lineWidth = 1.6;
    for (let i = 0, c2 = cnt(n, 18, 128); i < c2; i++) {
      const cyc = t * rate * (0.6 + h(i, seed + 3)) + h(i, seed + 4) * 10, k = Math.floor(cyc),
        tw = Math.sin(Math.PI * (cyc - k));
      const x = r.x + h(i * 31 + k, seed) * r.w, y = r.y + Math.pow(h(i * 17 + k, seed + 1), 0.8) * r.h;
      const [X, Y] = P.pt(x, y), z = size * (0.4 + (r.h ? 0.6 * (y - r.y) / r.h : 0)) * tw;
      g.globalAlpha = a * tw; g.beginPath(); g.moveTo(X - z * 2, Y); g.lineTo(X + z * 2, Y);
      g.moveTo(X, Y - z * 0.8); g.lineTo(X, Y + z * 0.8); g.stroke();
    }
    g.restore();
  };
  FK.surf = { ring, crown, wake, floater, glints };
})();
