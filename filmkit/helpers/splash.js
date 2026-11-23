// filmkit helper (opt-in: "helpers": ["splash"]): FK.splashes = {ring, crown, wake, floater}, water-plane effects,
// pure in t.
// ring(g, x, y, t0, t, {r0 6, r1 70, life 1.6, n 3, gap .22, lw 2.2, a 1.25, sq .28, c, d}); crown(g, x, y, t0,
// t, {s, n 8, life .9, seed, c, e, col 1});
// wake(g, pathFn(tau)->[x, y], t, {t0, t1, step .05, life 1.1, w0 6, w1 46, sq, spread 1.1, a 1.5});
// floater(g, id, x, y, t, {s .3, frame 1, alt 3, wl 50, flip, ph, until, ringT 1.3, ringR 52, a}): a cycle
// sitting in water.
(() => {
  const FK = window.FK;
  const SQ = .28, E = Math.PI * 2;
  const ellipse = (g, x, y, rx, ry, dy, col, mode, a, lw) => {
    g.save(); g.globalCompositeOperation = mode; g.globalAlpha = a; g.strokeStyle = col;
    g.lineWidth = lw; g.lineCap = 'round';
    g.beginPath(); g.ellipse(x, y + dy, rx, ry, 0, 0, E); g.stroke(); g.restore();
  };
  const ring = (g, x, y, t0, t, o = {}) => {
    const { r0 = 6, r1 = 70, life = 1.6, n = 3, gap = .22, lw = 2.2, a = 1.25,
      sq = SQ, c = '#e4eeff', d = '#222c66' } = o;
    for (let i = 0; i < n; i++) {
      const q = (t - t0 - i * gap) / life; if (q <= 0 || q >= 1) continue;
      const r = r0 + (r1 - r0) * (1 - Math.pow(1 - q, 2.2)) * (1 - .12 * i),
        f = Math.pow(1 - q, 1.3) * a * (1 - .22 * i), w = lw * (1.15 - .6 * q);
      ellipse(g, x, y, r, r * sq, 2, d, 'multiply', f * .75, w * 1.3);
      ellipse(g, x, y, r, r * sq, 0, c, 'screen', f, w);
    }
  };
  const crown = (g, x, y, t0, t, o = {}) => {
    const { s = 1, n = 8, life = .9, seed = 1, c = '#f2f8ff', e = '#5a78b8', col = 1 } = o, tau = t - t0;
      if (tau <= 0 || tau >= life) return;
    const f = 1 - tau / life;
    // centre column: rises and collapses in .38 s, a stretched pale ellipse with a dark edge
    const ct = .38;
    if (tau < ct && col > 0) {
      const k = Math.sin(Math.PI * tau / ct), h = 54 * s * col * k * (.8 + .4 * FK.hash(0, seed)),
        w = 9 * s * (1 - .35 * k) + 2;
      g.save(); g.fillStyle = c; g.strokeStyle = e; g.globalAlpha = .9 * (1 - tau / ct * .4); g.lineWidth = 1.2;
      g.beginPath(); g.moveTo(x - w, y); g.quadraticCurveTo(x - w * .8, y - h, x, y - h - 6 * s);
        g.quadraticCurveTo(x + w * .8, y - h, x + w, y); g.closePath(); g.fill(); g.stroke(); g.restore();
    }
    // crown droplets: ballistic, each leaves the rim at its own angle; seen from the side so x spreads and y is the arc
    for (let i = 0; i < n; i++) {
      // angle a < 0 = up
      const a = -Math.PI * (.12 + .76 * (i + .5 * FK.hash(i, seed)) / n),
        sp = (150 + 120 * FK.hash(i, seed + 3)) * s, vx = Math.cos(a) * sp * .8, vy = Math.sin(a) * sp * 1.4 - 40 * s;
      const px = x + vx * tau, py = y + vy * tau + 520 * s * tau * tau,
        dead = py > y + 4 && tau > .15; if (dead) continue;
      const r = (2.2 + 2.4 * FK.hash(i, seed + 7)) * s * (.6 + .4 * f),
        sx = vx * .035, sy = (vy + 1040 * s * tau) * .035;
      g.save(); g.globalAlpha = Math.min(1, f * 1.6); g.strokeStyle = e; g.lineWidth = r * 1.7; g.lineCap = 'round';
      g.beginPath(); g.moveTo(px - sx, py - sy); g.lineTo(px, py); g.stroke();
      g.strokeStyle = c; g.lineWidth = r * 1.1; g.beginPath(); g.moveTo(px - sx, py - sy); g.lineTo(px, py); g.stroke();
        g.restore();
    }
    // foot pit: a dark squashed ring that closes
    g.save(); g.globalAlpha = .35 * f; g.globalCompositeOperation = 'multiply'; g.fillStyle = '#222c66'; g.beginPath();
      g.ellipse(x, y + 1, 16 * s * (1 + tau), 16 * s * SQ * (1 + tau), 0, 0, E); g.fill(); g.restore();
  };
  const wake = (g, pathFn, t, o = {}) => {
    const { t0 = -1e9, t1 = 1e9, step = .05, life = 1.1, w0 = 6, w1 = 46, sq = SQ, spread = 1.1, a = 1.5 } = o;
    const k0 = Math.ceil((t - life) / step), k1 = Math.floor(t / step), arm = (tau, sg) => {
      const q = (t - tau) / life, w = w0 + (w1 - w0) * (1 - Math.pow(1 - q, 1.7)),
        [px, py] = pathFn(tau), [qx] = pathFn(tau + .04), dir = qx >= px ? 1 : -1;
      return [px - dir * w * .5, py + sg * w * sq * spread, Math.pow(1 - q, 1.25) * a, w];
    };
    // the two arms of the V: short wobbling segments joining successive samples, widening and fading with age;
    // light on top, dark 2 px below
    for (const sg of [-1, 1]) for (let k = k0; k < k1; k++) {
      const ta = k * step, tb = ta + step; if (ta < t0 || tb > t1 || (t - ta) / life >= 1) continue;
      const A = arm(ta, sg), B = arm(tb, sg), wa = 1.6 * Math.sin(ta * 53 + sg),
        wb = 1.6 * Math.sin(tb * 53 + sg), f = Math.min(1, A[2]);
      g.save(); g.lineCap = 'round';
      g.globalCompositeOperation = 'multiply'; g.strokeStyle = '#222c66'; g.globalAlpha = f * .55; g.lineWidth = 2.2;
        g.beginPath(); g.moveTo(A[0], A[1] + wa + 2); g.lineTo(B[0], B[1] + wb + 2); g.stroke();
      g.globalCompositeOperation = 'screen'; g.strokeStyle = '#e4eeff'; g.globalAlpha = f; g.lineWidth = 1.5 * (.4 + f);
        g.beginPath(); g.moveTo(A[0], A[1] + wa); g.lineTo(B[0], B[1] + wb); g.stroke(); g.restore();
    }
    // ripple rings left on the centre line, every fourth sample, widening and fading
    for (let k = k0; k <= k1; k++) {
      const tau = k * step; if (k % 6 || tau < t0 || tau > t1) continue;
      const q = (t - tau) / life; if (q <= 0 || q >= 1) continue;
      const [px, py] = pathFn(tau), w = w0 + (w1 - w0) * (1 - Math.pow(1 - q, 1.7)), f = Math.pow(1 - q, 1.3) * a;
      ellipse(g, px, py, w * .5, w * .5 * sq, 2, '#222c66', 'multiply', f * .45, 2);
      ellipse(g, px, py, w * .5, w * .5 * sq, 0, '#e4eeff', 'screen', f * .8, 1.4);
    }
  };
  const floater = (g, id, x, y, t, o = {}) => {
    const { s = .3, frame = 1, alt = 3, wl = 50, flip = false, ph = 0,
      until = 1e9, ringT = 1.3, ringR = 52, a = 1 } = o;
    // slow rings: one set per ringT, phase offset ph; only those born before the dove left, they finish spreading after
    for (let k = Math.floor((t - 1.7) / ringT) - 1; k <= Math.floor(t / ringT); k++) {
      const t0 = k * ringT + ph * ringT; if (t0 >= until || t0 > t) continue;
      ring(g, x, y + wl * s - 1, t0, t, { r0: 5 * s / .3, r1: ringR * s / .3 * 1.25,
        life: 1.7, n: 2, gap: .3, a: .9 * a, lw: 1.5 });
    }
    if (t >= until) return;
    const bob = 1.1 * Math.sin(E * t / 2.6 + ph * 6) * s / .3, tilt = .03 * Math.sin(E * t / 3.1 + ph * 4);
    const twitch = Math.floor((t * 6 + ph * 20) % 24) === 0, fr = twitch ? alt : frame, wy = y + wl * s;
    g.save(); g.beginPath(); g.rect(x - 400 * s, y - 400 * s, 800 * s, wl * s + 400 * s - 0); g.clip();
    FK.sprite(g, id, x, y + bob, { s, frame: fr, flip, rot: tilt, a }); g.restore();
    // reflection: mirrored about the waterline, faint, clipped under it
    g.save(); g.beginPath(); g.rect(x - 400 * s, wy, 800 * s, 300 * s);
    g.clip(); g.translate(0, 2 * wy); g.scale(1, -1);
    FK.sprite(g, id, x, y + bob, { s, frame: fr, flip, rot: -tilt, a: .22 * a }); g.restore();
    // waterline: dark lip under the body, light line in front
    g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = .45 * a; g.fillStyle = '#26306a'; g.beginPath();
      g.ellipse(x + 2 * s, wy + 1, 120 * s, 12 * s, 0, 0, E); g.fill(); g.restore();
    ellipse(g, x, wy + bob * .3, 112 * s, 9 * s, 0, '#e4eeff', 'screen', .55 * a, 1.2);
  };
  FK.splashes = { ring, crown, wake, floater };
})();
