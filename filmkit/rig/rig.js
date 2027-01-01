// filmkit rig: pure-in-t life (breath, blink, sway, life, lid, part, cut, nod, flick, crank, follow). Needs engine.js.
(() => {
  const FK = window.FK, TAU = Math.PI * 2;
  const breath = (t, o = {}) => Math.sin(TAU * ((o.hz ?? 0.38) * t + (o.ph || 0))) * (o.amp ?? 0.007);
  const blink = (t, o = {}) => { // one blink per `every` seconds (jittered 0.75..1.25), close 25% / hold 20% / open 55%
    const { seed = 0, every = 4, dur = 0.2 } = o, first = o.first ?? 1 + FK.hash(0, seed) * every * 0.5;
    const k = Math.floor((t - first) / every);
    if (t < first || k < 0) return 0;
    const at = j => (t - (first + j * every + (FK.hash(j + 1, seed) - 0.5) * every * 0.5)) / dur; // jittered slot j
    const v = q => q < 0 || q > 1 ? 0 : q < 0.25 ? q / 0.25 : q < 0.45 ? 1 : 1 - (q - 0.45) / 0.55;
    return Math.max(v(at(k)), v(at(k + 1))); // an early-jittered next blink can fall inside slot k
  };
  const sway = (t, o = {}) => FK.clamp(FK.noise(t * (o.hz ?? 0.25) * 2, 0, o.seed || 0) * (o.amp ?? 1) * 1.6, -1, 1);
  const life = (t, o = {}) => ({ // px values at 1080p; the shot scales them
    chest: 3.5 * Math.sin(TAU * t / 2.6 + (o.seed || 0)), headDy: 4 * Math.sin(TAU * t / 2.6 + (o.seed || 0) - 0.7),
    headRot: 0.025 * sway(t, { hz: 0.18, seed: (o.seed || 0) + 5 }), sway: sway(t, { seed: o.seed }),
    blink: blink(t, o),
  });
  const lid = (g, o) => { // skin-coloured lid sliding down over an eye + a lash line; k = blink() 0..1
    const { x, y, rx, ry, k, skin = '#e8b894', ink = '#3a2a2a', rot = 0 } = o;
    if (k <= 0.02) return;
    g.save(); g.translate(x, y); g.rotate(rot);
    g.beginPath(); g.ellipse(0, 0, rx * 1.05, ry * 1.1, 0, 0, TAU); g.clip();
    g.fillStyle = skin; g.fillRect(-rx * 1.2, -ry * 1.2, rx * 2.4, ry * 2.4 * k);
    g.strokeStyle = ink; g.lineWidth = Math.max(1.2, ry * 0.25); g.lineCap = 'round';
    g.beginPath(); g.moveTo(-rx, -ry * 1.1 + ry * 2.2 * k); g.lineTo(rx, -ry * 1.1 + ry * 2.2 * k); g.stroke();
    g.restore();
  };
  // sprite `id` rotated about pivot [px, py] (layer coords); default draws it anchored at the pivot, or call fn(g)
  const part = (g, id, pivot, rot, fn, o = {}) => {
    g.save(); g.translate(pivot[0], pivot[1]); g.rotate(rot); g.translate(-pivot[0], -pivot[1]);
    if (fn) fn(g); else FK.sprite(g, id, pivot[0], pivot[1], o);
    g.restore();
  };
  // walk cycle synced to travel: dist = world px travelled; manifest cycle {frames, stride (sprite px per full cycle)}.
  // -> {frame, bob (px, 0 at a contact pose, up at passing), ph}; with feet planted, stride*s = world px per cycle
  const walk = (dist, o) => {
    const step = o.stride * (o.s || 1), ph = step ? ((dist / step) % 1 + 1) % 1 : 0;
    return { frame: Math.floor(ph * o.n) % o.n, bob: (o.bob ?? 3) * (0.5 - 0.5 * Math.cos(4 * Math.PI * ph)), ph };
  };
  // tail/limb sway: sprite drawn in vertical strips; strips left of fraction `x1` shift in y by dy(u), u = 0 at x1 .. 1 at the tip
  const strips = (g, id, x, y, o) => {
    const a = FK.A[id], im = a.frames ? a.frames[o.frame || 0] : a.el, w = im.naturalWidth || im.width, h = im.naturalHeight || im.height, s = o.s || 1;
    const ax = a.m.ax ?? (a.m.fx ?? 0.5) * w, ay = a.m.ay ?? (a.m.fy ?? 1) * h;
    const N = Number.isFinite(o.n) && o.n > 0 ? Math.min(Math.floor(o.n), 256) : 24, x1 = o.x1 * w;
    for (let i = 0; i < N; i++) {
      const sx = x1 * i / N, sw = x1 / N + 1, u = 1 - (i + 0.5) / N;
      g.drawImage(im, sx, 0, sw, h, x + (sx - ax) * s, y + (o.dy(u) - ay) * s, sw * s, h * s);
    }
    g.drawImage(im, x1, 0, w - x1, h, x + (x1 - ax) * s, y - ay * s, (w - x1) * s, h * s);
  };
  // --- polygon cutouts of ONE sprite rigged about pivots. o = sprite opts (+ src canvas with key).
  // parts: [{poly: [[x, y]..] in sprite px (run 15-25 px past the joint), erase (cut
  // from the base, default poly), pivot, rot, dx, dy, sx, sy, of (index of an earlier
  // parent), attach: fn(g) drawn under the part}]; keep |rot| < 0.09
  const cache = new Map(), D = Math.PI / 180;
  const poly = (x, P) => { x.beginPath(); P.forEach((p, i) => x[i ? 'lineTo' : 'moveTo'](p[0], p[1])); x.closePath(); };
  const build = (el, parts) => {
    const w = el.naturalWidth || el.width, h = el.naturalHeight || el.height, base = FK.mk(w, h);
    const bx = base.getContext('2d');
    bx.drawImage(el, 0, 0); bx.globalCompositeOperation = 'destination-out'; bx.fillStyle = '#000';
    parts.forEach(p => { poly(bx, p.erase || p.poly); bx.fill(); });
    // each part's ancestors as drawn: only an earlier index is a parent (see cut), so the walk strictly descends and ends
    const under = parts.map((p, i) => { const a = []; for (let c = i, q = p.of; Number.isInteger(q) && q >= 0 && q < c; c = q, q = parts[q].of) a.push(q); return a; });
    const cuts = parts.map((p, i) => {
      const xs = p.poly.map(q => q[0]), ys = p.poly.map(q => q[1]), x0 = Math.max(0, Math.floor(Math.min(...xs)));
      const y0 = Math.max(0, Math.floor(Math.min(...ys))), x1 = Math.min(w, Math.ceil(Math.max(...xs)));
      const y1 = Math.min(h, Math.ceil(Math.max(...ys))), c = FK.mk(x1 - x0, y1 - y0), x = c.getContext('2d');
      x.translate(-x0, -y0); x.save(); poly(x, p.poly); x.clip(); x.drawImage(el, 0, 0); x.restore();
      x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000';
      parts.forEach((q, j) => { if (under[j].includes(i)) { poly(x, q.erase || q.poly); x.fill(); } }); // valid (earlier) descendants draw separately
      return { c, x0, y0 };
    });
    return { base, cuts };
  };
  const cut = (g, id, x, y, o = {}, parts = []) => {
    const a = FK.A[id];
    let el = o.src || (a && (a.frames ? a.frames[o.frame || 0] : a.el));
    if (!el) throw new Error('rig.cut: no sprite ' + id);
    const k0 = (o.key || id) + '#' + (o.frame || 0) + (o.tint ? '|t' + o.tint.c + o.tint.a + o.tint.mode : '');
    if (o.tint && !o.src) el = FK.tinted(k0, el, o.tint.c, o.tint.a, o.tint.mode);
    const key = k0 + '|' + parts.map(p => [p.poly, p.erase || '', p.of ?? ''].join('/')).join('|');
    if (!cache.has(key)) cache.set(key, build(el, parts));
    const b = cache.get(key), w = el.naturalWidth || el.width, h = el.naturalHeight || el.height, m = (a && a.m) || {};
    const ax = o.ax ?? (o.fx != null ? o.fx * w : m.ax ?? (m.fx ?? 0.5) * w), T = [];
    const ay = o.ay ?? (o.fy != null ? o.fy * h : m.ay ?? (m.fy ?? 1) * h);
    if (o.shadow) FK.shadow(g, x, y, o.shadow.w, o.shadow.h, { a: o.shadow.a });
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot);
    g.scale((o.flip ? -1 : 1) * (o.sx ?? o.s ?? 1), o.sy ?? o.s ?? 1);
    if (o.a != null) g.globalAlpha = o.a;
    if (o.op) g.globalCompositeOperation = o.op;
    g.translate(-ax, -ay); g.drawImage(b.base, 0, 0);
    parts.forEach((p, i) => {
      g.save();
      const pm = Number.isInteger(p.of) && p.of >= 0 && p.of < i ? T[p.of] : null; // a missing, forward, cyclic or non-integer parent falls back to the root pose
      if (pm) g.setTransform(pm); // the parent's final matrix (already includes the sprite placement)
      const [px, py] = p.pivot || [0, 0], c = b.cuts[i];
      g.translate(p.dx || 0, p.dy || 0); g.translate(px, py); if (p.rot) g.rotate(p.rot); g.scale(p.sx ?? 1, p.sy ?? 1);
      g.translate(-px, -py); T[i] = g.getTransform(); g.drawImage(c.c, c.x0, c.y0);
      if (p.attach) p.attach(g);
      g.restore();
    });
    g.restore();
    if (o.form && FK.formOverlay && !parts.length) FK.formOverlay(g, k0, el, x, y, ax, ay, o, o.form);   // posed parts would leave the shade on the rest pose
  };
  // --- curves stepped on twos (o.fps, 12). nod: head angle in rad, a slow drift plus a quick nod every o.period s
  // (amp in deg, 2; negative = face down); flick: damped wiggle -1..1 at hashed times; crank: pedal phase in turns 0..1
  const nod = (t, o = {}) => {
    t = FK.onTwos(t, o.fps); const per = o.period ?? 3.2, sd = o.seed ?? 0, ph = o.ph ?? 0;
    let v = 0.45 * Math.sin(TAU * t / (per * 2.3) + ph + sd) + 0.3 * Math.sin(TAU * t / (per * 0.83) + 1.7 + sd * 2);
    if (o.pulse !== false) {
      const k = Math.floor(t / per), u = (t - k * per - (0.2 + 0.55 * FK.hash(k, sd)) * per) / 0.55;
      if (FK.hash(k, sd + 5) < 0.8 && u > 0 && u < 1) v -= 1.1 * Math.sin(Math.PI * u) ** 2 * (u < 0.5 ? 1 : 0.85);
    }
    return v * (o.amp ?? 2) * D;
  };
  const flick = (t, seed = 0, o = {}) => { // o: every (3.4 s), p (.85), dur (.34)
    t = FK.onTwos(t, o.fps); const ev = o.every ?? 3.4, k = Math.floor(t / ev);
    const u = (t - k * ev - (0.2 + 0.6 * FK.hash(k, seed)) * ev) / (o.dur ?? 0.34);
    if (FK.hash(k, seed + 7) > (o.p ?? 0.85) || u < 0 || u >= 1) return 0;
    return Math.sin(TAU * 1.6 * u) * (1 - u) ** 1.2;
  };
  const crank = (t, rps, fps = 12) => { const v = FK.onTwos(t, fps) * rps; return v - Math.floor(v); };
  // follow: linked parts track one driver to lesser degrees (eyes look, head and glasses follow), so a held face reads
  // as one body. drive: a function of t (each part reads it `lag` s late) or a number (lag ignored); per part k (share), lag,
  // dead (no move until |drive| passes it, then it grows from 0, so no jump), max (cap). -> {name: value}. Pure in t.
  const follow = (drive, t, parts) => {
    const out = {};
    for (const [n, p] of Object.entries(parts)) {
      const v = typeof drive === 'function' ? drive(t - (p.lag || 0)) : drive, d = p.dead || 0;
      const w = (Math.abs(v) <= d ? 0 : Math.sign(v) * (Math.abs(v) - d)) * (p.k ?? 1);
      out[n] = p.max != null ? FK.clamp(w, -p.max, p.max) : w;
    }
    return out;
  };
  FK.rig = { breath, blink, sway, life, lid, part, walk, strips, cut, nod, flick, crank, follow };
})();
