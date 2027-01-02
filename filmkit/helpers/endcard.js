// Standard end card. The engine calls FK.endcard(g, T, o) over the last o.seconds of the film (at most 40% of its length) when timeline.json has an "endcard"
// object (`filmkit new` writes one; "endcard": false opts out). o: { seconds = 4, title = 'FilmKit', lines = [one per credited model],
// repo = 'github.com/chimera-defi/filmkit', org = 'Chimeric Labs', site = 'chimericlabs.xyz' }; the site line sits under the org in large type so a viewer can read it as a link. No disclaimer line: credit the models, nothing else.
(() => {
  const FK = window.FK;
  FK.endcard = (g, T, o = {}) => {
    o = o && typeof o === 'object' ? o : {};
    const W = FK.W, H = FK.H, D = FK.timelineDuration(FK.TL), secs = typeof o.seconds === 'number' && Number.isFinite(o.seconds) ? o.seconds : 4, n = Math.min(secs, Math.max(0, D) * 0.4);
    if (!Number.isFinite(W) || !Number.isFinite(H) || !(W > 0) || !(H > 0) || !Number.isFinite(D)) return;
    if (!(n > 0)) return;
    if (!Number.isFinite(T)) return;
    const a = FK.clamp((T - (D - n)) / 0.25); if (!(a > 0)) return;
    g.save();
    try {
      const text = (v, d) => typeof v === 'string' ? v : d;
      const lines = Array.isArray(o.lines) ? o.lines.filter(l => typeof l === 'string') : [];
      const portrait = H > W, margin = portrait ? 56 : 84, x = margin * 1.4, maxW = W - x - margin, y0 = H * (portrait ? 0.34 : 0.26);
      const font = (px, bold) => { g.font = `${bold ? 900 : 700} ${px}px Inter, sans-serif`; };
      const wide = (s, px, bold) => { font(px, bold); return g.measureText(s).width; };
      const blank = s => !s || !String(s).trim();
      const wrap = (s, sz) => { if (blank(s)) return []; const out = []; let cur = ''; for (const w of s.split(' ')) { if (cur && wide(cur + ' ' + w, sz) > maxW) { out.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w; } return [...out, cur]; };
      // rows [text, px, colour, bold, gap-after]; shrink the whole card until it ends above 90% of the frame (long credit lists)
      const rows = (sz, compact) => { const r = [], title = text(o.title, 'FilmKit');
        if (!blank(title)) r.push([title, sz * (compact ? 1.5 : 2.3), '#ff5a1f', true, sz * (compact ? 0.1 : 0.4)]);
        for (const l of lines) for (const p of wrap(l, sz)) r.push([p, sz, '#f4f1ea', false, 0]);
        if (r.length) r[r.length - 1][4] += sz * (compact ? 0.2 : 0.8);
        for (const q of [[text(o.org, 'Chimeric Labs'), sz * (compact ? 1 : 1.1), '#ff5a1f', true, sz * (compact ? 0.04 : 0.45)],
          [text(o.site, 'chimericlabs.xyz'), sz * (compact ? 1.3 : 1.9), '#f4f1ea', true, sz * (compact ? 0.04 : 0.15)],
          [text(o.repo, 'github.com/chimera-defi/filmkit'), sz * (compact ? 1.05 : 1.35), '#f4f1ea', true, 0]]) if (!blank(q[0])) r.push(q);
        return r; };
      let lh = 1.15, top = y0;
      const height = r => r.reduce((h, q) => h + q[1] * lh + q[4], 0);
      let sz = portrait ? W * 0.062 : W * 0.0285, r = rows(sz, false); const floor = 11.2 * W / 390;
      for (let i = 0; i < 12 && top + height(r) > H * 0.92; i++) { sz *= 0.92; r = rows(sz, false); if (sz < floor) { sz = floor; r = rows(sz, false); break; } }
      if (top + height(r) > H * 0.92) { lh = 1.02; top = H * 0.06; let csz = Math.min(sz, floor); r = rows(csz, true);
        while (top + height(r) > H * 0.92 && csz > 1) { csz *= 0.92; r = rows(csz, true); } }
      g.globalAlpha = a * 0.9; g.fillStyle = '#08080a'; g.fillRect(0, 0, W, H); g.globalAlpha = a;
      g.textAlign = 'left'; g.textBaseline = 'alphabetic'; let y = top;
      for (const [t, px0, col, bold, gap] of r) { const w = wide(t, px0, bold), px = w > maxW ? px0 * (maxW / w) : px0; font(px, bold); g.fillStyle = col; g.fillText(t, x, y); y += px0 * lh + gap; }
    } finally { g.restore(); }
  };
})();
