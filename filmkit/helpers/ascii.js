// Opt-in "ascii": FK.ascii(mapURL) -> {draw(g, t, {u, loop, x, y, w, h, alpha})}.
// Independent dot-grid draw inspired by ascii-art's tone cells and periodic shimmer.
// No upstream engine or lattice data. u is an explicit 0..1 reveal; t is seconds.
// Optional ring {cx, cy, r, w, gain}: a travelling band (map units 0..1, r and w in widths of the map)
// that swells and brightens the dots it passes over; animate r for a shockwave or a scan.
(() => {
  const FK = window.FK, TAU = Math.PI * 2;
  const clamp = x => Math.max(0, Math.min(1, x));
  const unit = (v, d) => typeof v === 'number' && !Number.isNaN(v) ? clamp(v) : d;
  const num = (v, d) => typeof v === 'number' && Number.isFinite(v) ? v : d;
  const TONE={'#':['#f0f0ec',.32],'.':['#787874',.13],'@':['#ffffff',.4],r:['#dc2848',.32],q:['#884050',.13]};
  const read = url => {
    const r = new XMLHttpRequest();
    r.open('GET', '/' + url.replace(/^\//, ''), false); r.send();
    if (r.status !== 200) throw new Error(`ascii: ${url} not found (${r.status})`);
    return r.responseText;
  };
  FK.ascii = (url, text) => {
    if (typeof url !== 'string') throw new Error('ascii: map url must be a string');
    if (text === undefined) text = read(url);
    if (typeof text !== 'string') throw new Error('ascii: map text must be a string');
    const rows = text.replace(/\r/g, '').replace(/\n+$/, '').split('\n');
    if (rows.some(row => /[^ #.@rq]/.test(row))) throw new Error('ascii: unsupported map character');
    const cols = rows.reduce((m, row) => Math.max(m, row.length), 0), dots = [];
    rows.forEach((row, j) => [...row].forEach((ch, i) => {
      if (ch === ' ') return; const [col, rad] = TONE[ch], dim = ch === '.' || ch === 'q';
      dots.push({j, px: i + .5, py: j + .5, off: dim ? .25 : 0, col, rad, phase: (i * 17 + j * 31) % 97 / 97 * TAU});
    }));
    if (!dots.length) throw new Error('ascii: empty map');
    return {draw(g, t, o = {}) {
      o = o && typeof o === 'object' ? o : {};
      const loop = o.loop ?? 8;
      if (!(loop > 0) || !Number.isFinite(loop)) throw new Error('ascii: loop must be positive');
      const u = unit(o.u, 1);
      if (u === 0) return;
      const time = num(t, 0), phase = ((time % loop + loop) % loop) / loop * TAU;
      const w = Math.max(0, num(o.w, FK.W)), h = Math.max(0, num(o.h, FK.H));
      // Generic tall cells; preserve portrait proportions and center in the layer box.
      const pitch = Math.min(w / (cols + 1), h / ((rows.length + 1) * 1.8));
      const ox = num(o.x, 0) + (w - cols * pitch) / 2;
      const oy = num(o.y, 0) + (h - rows.length * pitch * 1.8) / 2;
      const ring = o.ring && typeof o.ring === 'object' ? o.ring : null;
      const rc = ring && {x: unit(ring.cx, .5), y: unit(ring.cy, .5), r: Math.max(0, num(ring.r, 0)),
        w: Math.max(num(ring.w, .08), 1e-6), gain: Math.max(0, num(ring.gain, 1))};
      g.save();
      const alpha = g.globalAlpha * unit(o.alpha, 1);
      for (const d of dots) {
        const reveal = clamp((u * (rows.length + 1) - d.j) / 2);
        if (reveal === 0) continue;
        let boost = 0;
        if (rc) {
          const dx = d.px / cols - rc.x, dyy = (d.py * 1.8 + d.off) / cols - rc.y * rows.length * 1.8 / cols;
          boost = clamp(1 - Math.abs(Math.sqrt(dx * dx + dyy * dyy) - rc.r) / rc.w) * rc.gain;
        }
        const r = pitch * d.rad * (1 + .8 * boost);
        g.fillStyle = d.col;
        g.globalAlpha = Math.min(alpha, alpha * reveal * (.9 + .1 * Math.sin(phase + d.phase)) * (1 + boost));
        g.beginPath();
        g.arc(ox + d.px * pitch, oy + d.py * pitch * 1.8 + d.off * pitch, r * reveal, 0, TAU);
        g.fill();
      }
      g.restore();
    }};
  };
})();
