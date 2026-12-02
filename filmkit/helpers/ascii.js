// Opt-in "ascii": FK.ascii(mapURL) -> {draw(g, t, {u, loop, x, y, w, h, alpha})}.
// Independent dot-grid draw inspired by ascii-art's tone cells and periodic shimmer.
// No upstream engine or lattice data. u is an explicit 0..1 reveal; t is seconds.
(() => {
  const FK = window.FK, TAU = Math.PI * 2;
  const clamp = x => Math.max(0, Math.min(1, x));
  const read = url => {
    const r = new XMLHttpRequest();
    r.open('GET', '/' + url.replace(/^\//, ''), false); r.send();
    if (r.status !== 200) throw new Error(`ascii: ${url} not found (${r.status})`);
    return r.responseText;
  };
  FK.ascii = (url, text = read(url)) => {
    const rows = text.replace(/\r/g, '').replace(/\n+$/, '').split('\n');
    if (rows.some(row => /[^ #.@rq]/.test(row))) throw new Error('ascii: unsupported map character');
    const cols = rows.reduce((m, row) => Math.max(m, row.length), 0), dots = [];
    rows.forEach((row, j) => [...row].forEach((ch, i) => {
      if (ch !== ' ') dots.push({i, j, ch, phase: (i * 17 + j * 31) % 97 / 97 * TAU});
    }));
    if (!dots.length) throw new Error('ascii: empty map');
    return {draw(g, t, o = {}) {
      const loop = o.loop ?? 8;
      if (!(loop > 0) || !Number.isFinite(loop)) throw new Error('ascii: loop must be positive');
      const u = clamp(o.u ?? 1);
      if (u === 0) return;
      const phase = ((t % loop + loop) % loop) / loop * TAU;
      const w = o.w ?? FK.W, h = o.h ?? FK.H;
      // Generic tall cells; preserve portrait proportions and center in the layer box.
      const pitch = Math.min(w / (cols + 1), h / ((rows.length + 1) * 1.8));
      const ox = (o.x ?? 0) + (w - cols * pitch) / 2;
      const oy = (o.y ?? 0) + (h - rows.length * pitch * 1.8) / 2;
      g.save();
      const alpha = g.globalAlpha * clamp(o.alpha ?? 1);
      for (const d of dots) {
        const reveal = clamp((u * (rows.length + 1) - d.j) / 2);
        if (reveal === 0) continue;
        const dim = d.ch === '.' || d.ch === 'q';
        const r = pitch * (dim ? .13 : d.ch === '@' ? .4 : .32);
        g.fillStyle = ({'#': '#f0f0ec', '.': '#787874', '@': '#ffffff', r: '#dc2848', q: '#884050'})[d.ch];
        g.globalAlpha = alpha * reveal * (.9 + .1 * Math.sin(phase + d.phase));
        g.beginPath();
        g.arc(ox + (d.i + .5) * pitch, oy + (d.j + .5) * pitch * 1.8 + (dim ? .25 * pitch : 0),
          r * reveal, 0, TAU);
        g.fill();
      }
      g.restore();
    }};
  };
})();
