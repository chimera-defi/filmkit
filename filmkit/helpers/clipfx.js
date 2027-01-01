// filmkit helper (opt-in: "clipfx"): code on top of a played clip. FK.clipfx = {breathe, track, flick}.
(() => {
  const FK = window.FK;
  FK.clipfx = {
    // breathe: an animal inside a take, box [x0, y0, x1, y1] in source-frame px, columns restretched (docs/CANVAS.md).
    breathe(g, id, P, box, t, o = {}) {
      const [x0, y0, x1, y1] = box, cw = o.cw ?? 6;
      if (![x0, y0, x1, y1, cw].every(Number.isFinite) || !(x1 > x0) || !(y1 > y0) || !(cw > 0)) return;
      const CW = Math.max(1, cw);
      const el = P.el || FK.A[id].frames[P.n],
        ym = FK.clamp(Number.isFinite(o.ym) ? o.ym : (y0 + y1) / 2, y0, y1),
        rawK = o.k ?? 0.5 - 0.5 * Math.cos(2 * Math.PI * (o.hz ?? 0.42) * t + (o.ph || 0)),
        k = FK.clamp(Number.isFinite(rawK) ? rawK : 0),
        amp = o.amp ?? 5,
        A = (Number.isFinite(amp) ? amp : 0) * (k * k * (3 - 2 * k));
      g.save(); g.imageSmoothingQuality = 'high';
      for (let x = x0; x < x1; x += CW) {
        const w = Math.min(CW, x1 - x), ow = Math.min(0.6, Math.max(0, x1 - x - w));
        const rawD = A * Math.pow(Math.sin(Math.PI * FK.clamp((x + w / 2 - x0) / (x1 - x0))), 1.4);
        if (!Number.isFinite(rawD)) continue;
        const d = FK.clamp(rawD, -(y1 - ym), ym - y0);
        if (Math.abs(d) < 0.05) continue;
        const [sx, sy0] = P.pt(x, y0), sw = (w + ow) * P.s;
        g.drawImage(el, x, y0, w + ow, ym - y0, sx, sy0, sw, (ym - d - y0) * P.s);
        g.drawImage(el, x, ym, w + ow, y1 - ym, sx, sy0 + (ym - d - y0) * P.s, sw, (y1 - ym + d) * P.s);
      }
      g.restore();
    },
    flick(t, t0) { const f = q => (q > 0 && q < 0.16 ? Math.pow(Math.sin(Math.PI * q / 0.16), 2) : 0);
    return f(t - t0) + 0.7 * f(t - t0 - 0.24); },
    track(keys, n) { // piecewise-linear [[frame, x, y], ...] at source frame n -> [x, y]; holds the ends
      const pts = Array.isArray(keys)
        ? keys.filter(k => Array.isArray(k) && k.length >= 3 && k.slice(0, 3).every(Number.isFinite)) : [];
      if (!pts.length || Number.isNaN(n)) return [0, 0];
      if (n <= pts[0][0]) return pts[0].slice(1, 3);
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i];
        if (n < b[0]) {
          const span = b[0] - a[0], u = span > 0 ? (n - a[0]) / span : 0;
          return [FK.lerp(a[1], b[1], u), FK.lerp(a[2], b[2], u)];
        }
      }
      return pts[pts.length - 1].slice(1, 3);
    },
  };
})();
