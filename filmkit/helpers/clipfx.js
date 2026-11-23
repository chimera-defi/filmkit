// filmkit helper (opt-in: "clipfx"): code on top of a played clip. FK.clipfx = {breathe, track, flick}.
(() => {
  const FK = window.FK;
  FK.clipfx = {
    // breathe: an animal inside a take, box [x0, y0, x1, y1] in source-frame px, columns restretched (docs/CANVAS.md).
    breathe(g, id, P, box, t, o = {}) {
      const el = P.el || FK.A[id].frames[P.n], [x0, y0, x1, y1] = box, ym = o.ym ?? (y0 + y1) / 2, CW = o.cw ?? 6;
      const k = o.k ?? 0.5 - 0.5 * Math.cos(2 * Math.PI * (o.hz ?? 0.42) * t + (o.ph || 0)),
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
      if (n <= keys[0][0]) return keys[0].slice(1);
      for (let i = 0; i < keys.length - 1; i++) {
        const a = keys[i], b = keys[i + 1], u = (n - a[0]) / (b[0] - a[0]);
        if (n < b[0]) return [FK.lerp(a[1], b[1], u), FK.lerp(a[2], b[2], u)];
      }
      return keys[keys.length - 1].slice(1);
    },
  };
  // ---- a take drawn fitted to the screen, with code owning its timing (cut 10's L.clip). id = manifest clip
  // "clip_<id>" ({file, fps, from?, to?, vf?}). P from frame() carries el, so breathe() above works on it; its boxes
  // are source px, which equal screen px when the clip is extracted at film size (manifest "vf": "scale=W:H").
  const W = () => FK.W, H = () => FK.H, C = Object.assign(FK.clipfx, {
    text: ['', '', ''], // lines engraved by plate(); a film sets its own (FK.clipfx.text = [l1, l2, stamp])
    // frame shown at shot time t: from + floor(t * rate) (rate < 0 plays backwards), o.map remaps source frames
    n(id, t, o = {}) {
      const c = FK.cyc('clip_' + id), n = Math.min(c.frames.length - 1,
        Math.max(0, (o.from || 0) + Math.floor(t * (o.rate ?? 30) + 1e-6)));
      return o.map ? o.map(n) : n;
    },
    // o: rate (source frames per film second, default 30; 0 = code picks the frame through map), from, map,
    // zoom >= 1, fx, fy (clip fraction at screen centre, clamped so no edge shows), dx, dy (screen px, after the
    // clamp). P.pt(x, y): clip px (W x H) -> screen
    frame(g, id, t, o = {}) {
      if (FK.lock) o = { ...o, zoom: 1, fx: 0.5, fy: 0.5 }; // render.js --lock: camera move off
      const c = FK.cyc('clip_' + id), n = C.n(id, t, o), el = c.frames[n], s = Math.max(1, o.zoom || 1);
      const x = FK.clamp(W() / 2 - (o.fx ?? 0.5) * W() * s, W() - W() * s, 0) + (o.dx || 0);
      const y = FK.clamp(H() / 2 - (o.fy ?? 0.5) * H() * s, H() - H() * s, 0) + (o.dy || 0);
      g.save(); g.imageSmoothingQuality = 'high'; g.drawImage(el, x, y, W() * s, H() * s); g.restore();
      return { n, s, x, y, el, pt: (px, py) => [x + px * s, y + py * s] };
    },
    // engraved brass plate (C.text: two lines + an ellipse stamp) at clip px (cx, cy), width w, slope = dy/dx
    plate(g, P, cx, cy, w, slope, a = 0.85, tx = -92) {
      const [x, y] = P.pt(cx, cy), u = w / 345 * P.s, [l1, l2, l3] = C.text;
      g.save(); g.transform(u, u * slope, 0, u, x, y); g.textAlign = 'center'; g.textBaseline = 'middle';
      for (const [dy, c] of [[1.2, `rgba(255,236,170,${a * 0.6})`], [0, `rgba(70,44,8,${a})`]]) {
        g.fillStyle = g.strokeStyle = c; g.font = '700 16px Georgia, "Times New Roman", serif';
        g.fillText(l1, tx, -9 + dy); g.fillText(l2, tx, 9 + dy);
        g.lineWidth = 1.5; g.beginPath(); g.ellipse(84, dy, 38, 17, 0, 0, 7); g.stroke();
        g.font = '700 13px Georgia, "Times New Roman", serif'; g.fillText(l3, 84, 1 + dy);
      }
      g.restore();
    },
  });
})();
