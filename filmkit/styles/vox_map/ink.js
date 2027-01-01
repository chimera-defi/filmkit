// vox-map ink: felt-marker strokes stamped along screen-space polylines (weight constant at any zoom), a dry crayon
// pass, arrows, dashed trails, circles, ink X, highlighter, written-on notes. Marker and crayon share ink colour, so
// overlap never thins (the brief's max() merge).
(() => {
  const FK = window.FK, V = (FK.vox_ = FK.vox_ || {});
  V.ink = (T, W, H) => {
    const I = T.ink, C = T.palette, hash = FK.hash, noise = FK.noise;
    const cr = (a, b, c, d, t) => 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t);
    const pts = p => (Array.isArray(p) ? p : []).filter(q => q && typeof q === 'object' && Number.isFinite(q[0]) && Number.isFinite(q[1]));
    const spline = (p, n = 24) => { // Catmull-Rom through screen points -> dense polyline
      p = pts(p);
      if (p.length < 2) return p;
      const o = [];
      for (let i = 0; i < p.length - 1; i++) {
        const a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(p.length - 1, i + 2)];
        for (let j = 0; j < n; j++) o.push([cr(a[0], b[0], c[0], d[0], j / n), cr(a[1], b[1], c[1], d[1], j / n)]);
      }
      o.push(p[p.length - 1]);
      return o;
    };
    const lens = p => p.reduce((c, q, i) => (c.push(i ? c[i - 1] + Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0), c), []);
    // stroke the first fraction u of polyline p: marker (5-6 px) + crayon (.32 width, 35 % dropouts); seed = boil seed
    const line = (g, p, u, seed = 0, o = {}) => {
      p = pts(p); o = o && typeof o === 'object' ? o : {};
      if (u <= 0 || p.length < 2) return;
      const c = lens(p), L = c[c.length - 1], end = L * Math.min(u, 1), w = Number.isFinite(o.w) && o.w > 0 ? o.w : I.w[1] - 0.5;
      const dash = Array.isArray(o.dash) && o.dash.length === 2 && o.dash.every(v => Number.isFinite(v) && v >= 0) && o.dash[0] + o.dash[1] > 0 ? o.dash : null;
      const st = I.stamp; let j = 1;
      const pt = d => { // point and normal at arc length d
        while (j < p.length - 1 && c[j] < d) j++;
        const a = p[j - 1], b = p[j], f = (d - c[j - 1]) / (c[j] - c[j - 1] || 1), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
        return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, -(b[1] - a[1]) / l, (b[0] - a[0]) / l];
      };
      g.save(); g.fillStyle = C.ink;
      for (const [pass, ww, drop] of [[0, w, 0], [1, w * I.crayon_w, I.dropout]]) {
        g.beginPath(); j = 1;
        for (let d = 0, i = 0; d <= end; d += st, i++) {
          if (dash && d % (dash[0] + dash[1]) > dash[0]) continue;
          if (drop && hash(i, seed * 7 + 5) < drop) continue;
          const q = pt(d), jx = noise(d / 40, 0, seed * 3 + pass) * 1.5, jy = noise(d / 40, 9, seed * 3 + pass) * 1.5;
          const off = pass ? noise(d / 15, 3, seed) * w * 0.55 : 0; // crayon rides the edge of the marker
          const r = (ww / 2) * (1 + I.wobble * noise(d / 9, 1, seed + pass)) * Math.min(1, 0.4 + (0.6 * Math.min(d, end - d)) / 14);
          const x = q[0] + jx + q[2] * off, y = q[1] + jy + q[3] * off;
          g.moveTo(x + r, y); g.arc(x, y, Math.max(r, 0.4), 0, 6.3);
        }
        g.fill();
      }
      g.restore();
    };
    const head = (g, p, seed) => { // arrowhead: 26 px strokes at +-.48 rad off the tangent
      p = pts(p);
      if (p.length < 2) return;
      const b = p[p.length - 1]; let a = p[Math.max(0, p.length - 8)];
      if (a[0] === b[0] && a[1] === b[1]) { // a zero-length tail still points along the incoming stroke
        let i = p.length - 2;
        while (i > 0 && p[i][0] === b[0] && p[i][1] === b[1]) i--;
        if (p[i][0] === b[0] && p[i][1] === b[1]) return;
        a = p[i];
      }
      const t = Math.atan2(b[1] - a[1], b[0] - a[0]) + Math.PI;
      for (const s of [-1, 1]) line(g, [b, [b[0] + Math.cos(t + s * I.arrow_rad) * I.arrow_head, b[1] + Math.sin(t + s * I.arrow_rad) * I.arrow_head]], 1, seed + s, { w: 5 });
    };
    return {
      spline, line,
      arrow(g, sp, u, seed, dashed) { // sp: dense screen polyline
        line(g, sp, u, seed, dashed ? { dash: I.trail_dash } : {}); if (u > 0.92) head(g, sp, seed);
      },
      circle(g, x, y, r, u, seed) { // hand-drawn ellipse with overshoot
        const p = [];
        for (let i = 0; i <= 64; i++) {
          const t = i / 64, a = -2.2 + t * Math.PI * 2.25, k = 1 + 0.05 * Math.sin(a * 2 + seed) + 0.07 * t;
          p.push([x + Math.cos(a) * r * k * 1.15, y + Math.sin(a) * r * k * 0.85]);
        }
        line(g, p, u, seed);
      },
      cross(g, x, y, f, seed) { // two 20 px strokes over 6 frames
        const h = I.x, n = I.x_frames / 2;
        line(g, [[x - h, y - h], [x + h, y + h]], FK.clamp(f / n), seed, { w: 6 });
        line(g, [[x + h, y - h], [x - h, y + h]], FK.clamp(f / n - 1), seed + 1, { w: 6 });
      },
      highlight(g, x0, x1, y, u, hh = 30) { // yellow multiply band, a little crooked
        if (u <= 0) return;
        g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = C.yellow; g.beginPath();
        const x = x0 - 8, w = (x1 - x0 + 16) * FK.clamp(u);
        g.moveTo(x, y - hh / 2); g.lineTo(x + w, y - hh / 2 + 3); g.lineTo(x + w + 3, y + hh / 2 + 2); g.lineTo(x + 2, y + hh / 2); g.fill(); g.restore();
      },
      note(g, text, x, y, size, k, seed) { // marker note, written on at 1.3 letters per frame; pivots at its left edge
        if (typeof text !== 'string') return;
        let n = Math.floor(k * T.note.letters_per_frame) + 1;
        g.save(); g.translate(x + (hash(seed, 1) - 0.5) * 3, y + (hash(seed, 2) - 0.5) * 3); g.rotate(((-2.5 + (hash(seed, 3) - 0.5) * 0.8) * Math.PI) / 180);
        g.font = `${size}px "${T.fonts.marker}"`; g.fillStyle = C.ink; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
        text.split('\n').forEach((l, i) => { const chars = [...l]; g.fillText(chars.slice(0, Math.max(0, n)).join(''), 0, i * size * 1.1); n -= chars.length; });
        g.restore();
      },
    };
  };
})();
