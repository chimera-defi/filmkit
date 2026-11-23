// filmkit helper (opt-in: "helpers": ["wind"]): FK.warp(g, id, x, y, t, {s, rot, flip, fx, fy | ax, ay, axis 'y'|'x', pin 'max'|'min',
// n=28, amp=8, speed=.5, len=.8, pow=1.6, bias=0, src, dry}) -> {at(ix, iy)}: image drawn in strips swaying in a travelling wave.
(() => {
  const FK = window.FK;
  FK.warp = (g, id, x, y, t, o = {}) => { // dry: true only answers at(); at() = layer coords of an image pixel after the warp
    const a = FK.need(id), el = o.src || a.el, w = el.naturalWidth || el.width, h = el.naturalHeight || el.height;
    const ax = o.ax ?? (o.fx ?? a.m.fx ?? 0.5) * w, ay = o.ay ?? (o.fy ?? a.m.fy ?? 1) * h;
    const { amp = 8, speed = 0.5, len = 0.8, pow = 1.6, bias = 0, axis = 'y', pin = 'max' } = o, s = o.s ?? 1;
    const len2 = axis === 'y' ? h : w, n = Math.max(o.n ?? 28, Math.ceil(len2 / 2)); // strips <= 2 image px: no stair-steps
    const off = f => (amp * Math.sin(2 * Math.PI * (f / len - speed * t))
      + 0.35 * amp * Math.sin(2 * Math.PI * (1.7 * f / len - 1.3 * speed * t) + 2) + bias) * Math.pow(f, pow); // layer px
    const fOf = p => FK.clamp(pin === 'max' ? 1 - p / len2 : p / len2), sg = (o.flip ? -1 : 1) * s, div = axis === 'y' ? sg : s;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale((o.flip ? -1 : 1) * (o.sx ?? s), o.sy ?? s);
      g.translate(-ax, -ay);
    for (let i = 0; i < n && !o.dry; i++) {
      const p0 = i * len2 / n, p1 = (i + 1) * len2 / n, d = off(fOf((p0 + p1) / 2)) / div;
      if (axis === 'y') g.drawImage(el, 0, p0, w, p1 - p0, d, p0, w, p1 - p0 + 1);
      else g.drawImage(el, p0, 0, p1 - p0, h, p0, d, p1 - p0 + 1, h);
    }
    g.restore();
    const co = Math.cos(o.rot || 0), si = Math.sin(o.rot || 0);
    return { at: (ix, iy) => {
      const d = off(fOf(axis === 'y' ? iy : ix)), lx = (ix - ax) * sg + (axis === 'y' ? d : 0), ly = (iy - ay) * s + (axis === 'x' ? d : 0);
      return [x + lx * co - ly * si, y + lx * si + ly * co];
    } };
  };
})();
