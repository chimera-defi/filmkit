// filmkit helper (opt-in: "clipfx"): code on top of a played clip. FK.clipfx = {breathe, track, flick}.
(() => {
  const FK = window.FK;
  FK.clipfx = {
    // breathe: an animal inside a take, box [x0, y0, x1, y1] in source-frame px, columns restretched (docs/CANVAS.md).
    breathe(g, id, P, box, t, o = {}) {
      const [x0, y0, x1, y1] = box, CW = o.cw ?? 6;
      if (!(x1 > x0) || !(y1 > y0) || !(CW > 0)) return;
      const el = P.el || FK.A[id].frames[P.n], ym = FK.clamp(o.ym ?? (y0 + y1) / 2, y0, y1);
      const k = FK.clamp(o.k ?? 0.5 - 0.5 * Math.cos(2 * Math.PI * (o.hz ?? 0.42) * t + (o.ph || 0))),
        A = (o.amp ?? 5) * (k * k * (3 - 2 * k));
      g.save(); g.imageSmoothingQuality = 'high';
      for (let x = x0; x < x1; x += CW) {
        const d = A * Math.pow(Math.sin(Math.PI * FK.clamp((x + CW / 2 - x0) / (x1 - x0))), 1.4);
        if (Math.abs(d) < 0.05) continue;
        const [sx, sy0] = P.pt(x, y0), sw = (CW + 0.6) * P.s;
        g.drawImage(el, x, y0, CW + 0.6, ym - y0, sx, sy0, sw, (ym - d - y0) * P.s);
        g.drawImage(el, x, ym, CW + 0.6, y1 - ym, sx, sy0 + (ym - d - y0) * P.s, sw, (y1 - ym + d) * P.s);
      }
      g.restore();
    },
    flick(t, t0) { const f = q => (q > 0 && q < 0.16 ? Math.pow(Math.sin(Math.PI * q / 0.16), 2) : 0);
    return f(t - t0) + 0.7 * f(t - t0 - 0.24); },
    track(keys, n) { // piecewise-linear [[frame, x, y], ...] at source frame n -> [x, y]; holds the ends
      if (!keys || !keys.length) return [0, 0];
      if (n <= keys[0][0]) return keys[0].slice(1);
      for (let i = 1; i < keys.length; i++) {
        const a = keys[i - 1], b = keys[i];
        if (n < b[0]) { const u = (n - a[0]) / (b[0] - a[0]); return [FK.lerp(a[1], b[1], u), FK.lerp(a[2], b[2], u)]; }
      }
      return keys[keys.length - 1].slice(1);
    },
  };
})();
