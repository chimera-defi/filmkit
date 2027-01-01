// filmkit helper (opt-in: "wheel"): FK.cycle (frame by time or distance), FK.spokes, FK.warp. Pure in t.
(() => {
  const FK = window.FK, TAU = Math.PI * 2;
  const cnt = (v, d, max) => Number.isFinite(v) ? Math.max(0, Math.min(Math.floor(v), max)) : d;
  const place = (g, x, y, o) => {
    g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale((o.flip ? -1 : 1) * (o.sx ?? o.s ?? 1), o.sy ?? o.s ?? 1);
  };
  const anchor = (a, o, w, h) => [o.ax ?? (o.fx != null ? o.fx * w : a.m.ax ?? (a.m.fx ?? 0.5) * w),
    o.ay ?? (o.fy != null ? o.fy * h : a.m.ay ?? (a.m.fy ?? 1) * h)];
  // Manifest cycle frame by time (fps, phase) or distance (o.dist px travelled, o.stride px per full cycle).
  // o.face 'left'|'right' flips when the art faces the other way (manifest "faces"). Other options as FK.sprite.
  FK.cycle = (g, id, t, x, y, o = {}) => {
    const a = FK.need(id), n = a.frames.length;
    const stride = o.stride ?? a.m.stride, step = stride * Math.abs(o.sx ?? o.s ?? 1),
      k = o.dist != null && Number.isFinite(o.dist) && step > 0 && Number.isFinite(step)
        ? Math.floor(o.dist / step * n + 1e-6)
        : Math.floor(t * (o.fps ?? a.m.fps ?? 12) + (o.phase || 0) + 1e-6);
    const frame = ((k % n) + n) % n, flip = !!o.flip !== !!(o.face && a.m.faces && o.face !== a.m.faces);
    FK.sprite(g, id, x, y, { ...o, frame, flip });
    return frame;
  };
  // Spokes over the wheels [[cx, cy, r], ...] (sprite px, manifest cycle entry "wheels"); rps turns/s, n spokes,
  // angle stepped at fps; placement options as FK.sprite.
  FK.spokes = (g, id, t, x, y, o = {}) => {
    const a = FK.need(id), frames = a.frames || [], fi = Number.isFinite(o.frame) ? Math.abs(Math.trunc(o.frame)) : 0,
      im = frames[fi % frames.length] || frames[0] || { naturalWidth: 0, naturalHeight: 0 };
    const { rps = 2, n = 12, fps = 24, color = 'rgba(70,55,45,.55)', lw = 1.3 } = o;
    const ang = TAU * (Number.isFinite(rps) ? rps : 2) * FK.onTwos(t, Number.isFinite(fps) ? fps : 24),
      [ax, ay] = anchor(a, o, im.naturalWidth, im.naturalHeight);
    g.save(); place(g, x, y, o); g.translate(-ax, -ay); g.strokeStyle = color; g.lineWidth = lw / (o.s ?? 1);
    for (const [cx, cy, r] of a.m.wheels || []) {
      g.save(); g.translate(cx, cy); g.rotate(ang); g.beginPath();
      for (let i = 0, m = cnt(n, 12, 128); i < m; i++) {
        const q = (i * TAU) / m, c = Math.cos(q), s = Math.sin(q);
        g.moveTo(c * r * 0.12, s * r * 0.12); g.lineTo(c * r * 0.93, s * r * 0.93);
      }
      g.stroke(); g.restore();
    }
    g.restore();
  };
  // Wind: an image drawn in strips shifted by a travelling sine, growing away from the pinned edge. o: s, rot, flip,
  // fx, fy | ax, ay, axis 'y' (rows shift sideways, pinned at the bottom unless pin: 'min') or 'x', n=28, amp (px at
  // the free end), speed, len (wavelength, fraction of the image), pow=1.6, bias, src (override canvas), dry (no draw).
  // Returns {at(ix, iy)}: layer coords of an image pixel after the warp, so a rider can stay on the plant.
  FK.warp = (g, id, x, y, t, o = {}) => {
    const a = FK.need(id), el = o.src || a.el, w = el.naturalWidth || el.width, h = el.naturalHeight || el.height;
    const [ax, ay] = anchor(a, o, w, h), { amp = 8, speed = 0.5, len = 0.8, pow = 1.6, bias = 0 } = o;
    const { axis = 'y', pin = 'max' } = o;
    const s = o.s ?? 1, rawL = axis === 'y' ? h : w, L2 = Number.isFinite(rawL) && rawL > 0 ? rawL : 0,
      sg = (o.flip ? -1 : 1) * s, sc = axis === 'y' ? sg : s;
    const n = Math.min(Math.max(cnt(o.n, 28, 2048), Math.ceil(L2 / 2)), 2048);
    const wave = f => amp * Math.sin(TAU * (f / len - speed * t))
      + 0.35 * amp * Math.sin(TAU * ((1.7 * f) / len - 1.3 * speed * t) + 2);
    const off = f => (wave(f) + bias) * Math.pow(f, pow);
    const fOf = p => (L2 ? FK.clamp(pin === 'max' ? 1 - p / L2 : p / L2) : 0);
    g.save(); place(g, x, y, o); g.translate(-ax, -ay);
    for (let i = 0; i < n && !o.dry; i++) {
      const p0 = (i * L2) / n, p1 = ((i + 1) * L2) / n, d = sc ? off(fOf((p0 + p1) / 2)) / sc : 0;
      if (axis === 'y') g.drawImage(el, 0, p0, w, p1 - p0, d, p0, w, p1 - p0 + 1);
      else g.drawImage(el, p0, 0, p1 - p0, h, p0, d, p1 - p0 + 1, h);
    }
    g.restore();
    const co = Math.cos(o.rot || 0), si = Math.sin(o.rot || 0);
    return { at: (ix, iy) => {
      const d = sc ? off(fOf(axis === 'y' ? iy : ix)) : 0, lx = (ix - ax) * sg + (axis === 'y' ? d : 0);
      const ly = (iy - ay) * s + (axis === 'x' ? d : 0);
      return [x + lx * co - ly * si, y + lx * si + ly * co];
    } };
  };
})();
