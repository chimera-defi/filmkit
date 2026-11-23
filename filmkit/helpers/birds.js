// filmkit helper (opt-in: "helpers": ["birds"]): FK.cycle(g, id, t, x, y, o) plays a manifest cycle; FK.spokes spins wheel spokes
// over it (manifest cycle "wheels": [[cx, cy, r], ...] in frame px); FK.bird flies a cycle along a path (faces travel direction).
(() => {
  const FK = window.FK;
  FK.cycle = (g, id, t, x, y, o = {}) => { // o: sprite options + fps, phase, face 'left'|'right' (flip if the art faces the other way)
    const c = FK.need(id), n = c.frames.length, fps = o.fps ?? c.m.fps ?? 12;
    const f = (((Math.floor(t * fps + (o.phase || 0) + 1e-6)) % n) + n) % n;
    const flip = !!o.flip !== !!(o.face && c.m.faces && o.face !== c.m.faces);
    FK.sprite(g, id, x, y, Object.assign({}, o, { frame: f, flip })); return f;
  };
  FK.spokes = (g, id, t, x, y, o = {}) => { // same placement options as FK.cycle plus rps=2, n=12, fps=24, color, lw=1.3
    const c = FK.need(id), { rps = 2, n = 12, fps = 24, color = 'rgba(70,55,45,.55)', lw = 1.3 } = o;
    const ang = 2 * Math.PI * rps * FK.onTwos(t, fps), im = c.frames[0], s = o.s ?? 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale((o.flip ? -1 : 1) * (o.sx ?? s), o.sy ?? s);
    g.translate(-(o.ax ?? (o.fx ?? c.m.fx ?? 0.5) * im.naturalWidth), -(o.ay ?? (o.fy ?? c.m.fy ?? 1) * im.naturalHeight));
    g.strokeStyle = color; g.lineWidth = lw / s;
    for (const [cx, cy, r] of c.m.wheels || []) {
      g.save(); g.translate(cx, cy); g.rotate(ang); g.beginPath();
      for (let i = 0; i < n; i++) {
        const a = i * 2 * Math.PI / n;
        g.moveTo(Math.cos(a) * r * 0.12, Math.sin(a) * r * 0.12); g.lineTo(Math.cos(a) * r * 0.93, Math.sin(a) * r * 0.93);
      }
      g.stroke(); g.restore();
    }
    g.restore();
  };
  // path: fn(t) -> [x, y] or [[t, x, y], ...] (Catmull-Rom). Banks with vertical speed, flaps via the cycle, bobs.
  // o: cycle options + bob=3, dir ('right' when nearly still), bank=.6 -> {x, y, vx, vy, rot, flip}
  FK.bird = (g, id, t, path, o = {}) => {
    const P = tt => (Array.isArray(path) ? FK.spline(path, tt) : path(tt)), [x0, y0] = P(t), [x1, y1] = P(t + 0.03), [x2, y2] = P(t - 0.03);
    const vx = (x1 - x2) / 0.06, vy = (y1 - y2) / 0.06, faces = FK.need(id).m.faces || 'right';
    const right = Math.abs(vx) < 6 ? (o.dir || 'right') === 'right' : vx > 0, flip = right !== (faces === 'right');
    const rot = FK.clamp(Math.atan2(vy * (right ? 1 : -1), Math.abs(vx) + 60) * (o.bank ?? 0.6), -0.5, 0.5);
    const y = y0 + Math.sin(t * 2 * Math.PI * 1.6 + (o.phase || 0) * 3) * (o.bob ?? 3);
    FK.cycle(g, id, t, x0, y, Object.assign({}, o, { rot, flip, face: undefined }));
    return { x: x0, y, vx, vy, rot, flip };
  };
})();
