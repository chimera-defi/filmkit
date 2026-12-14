// Standard end card. The engine calls FK.endcard(g, T, o) over the last o.seconds of the film (at most 40% of its length) when timeline.json has an "endcard"
// object (`filmkit new` writes one; "endcard": false opts out). o: { seconds = 4, title = 'FilmKit', lines = [one per credited model],
// repo = 'github.com/chimera-defi/filmkit', org = 'Chimeric Labs', site = 'chimericlabs.xyz' }; the site line sits under the org in large type so a viewer can read it as a link. No disclaimer line: credit the models, nothing else.
(() => {
  const FK = window.FK;
  FK.endcard = (g, T, o = {}) => {
    const W = FK.W, H = FK.H, D = FK.timelineDuration(FK.TL), n = Math.min(o.seconds ?? 4, D * 0.4), a = FK.clamp((T - (D - n)) / 0.25); if (a <= 0) return;
    const portrait = H > W, x = (portrait ? 56 : 84) * 1.4, maxW = W - x - (portrait ? 56 : 84), y0 = H * (portrait ? 0.34 : 0.26);
    const font = (px, bold) => { g.font = `${bold ? 900 : 700} ${px}px Inter, sans-serif`; };
    const wide = (s, px, bold) => { font(px, bold); return g.measureText(s).width; };
    const wrap = (s, sz) => { const out = []; let cur = ''; for (const w of s.split(' ')) { if (cur && wide(cur + ' ' + w, sz) > maxW) { out.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w; } return [...out, cur]; };
    // rows [text, px, colour, bold, gap-after]; shrink the whole card until it ends above 90% of the frame (long credit lists)
    const rows = sz => { const r = [[o.title ?? 'FilmKit', sz * 2.3, '#ff5a1f', true, sz * 0.4]];
      for (const l of o.lines || []) for (const p of wrap(l, sz)) r.push([p, sz, '#f4f1ea', false, 0]);
      r[r.length - 1][4] += sz * 0.8; r.push([o.org ?? 'Chimeric Labs', sz * 1.1, '#ff5a1f', true, sz * 0.45], [o.site ?? 'chimericlabs.xyz', sz * 1.9, '#f4f1ea', true, sz * 0.15], [o.repo ?? 'github.com/chimera-defi/filmkit', sz * 1.35, '#f4f1ea', true, 0]); return r; };
    const height = r => r.reduce((h, q) => h + q[1] * 1.3 + q[4], 0);
    let sz = portrait ? W * 0.062 : W * 0.0285, r = rows(sz); for (let i = 0; i < 12 && y0 + height(r) > H * 0.92; i++) { sz *= 0.92; r = rows(sz); }
    g.save(); g.globalAlpha = a * 0.9; g.fillStyle = '#08080a'; g.fillRect(0, 0, W, H); g.globalAlpha = a;
    g.textAlign = 'left'; g.textBaseline = 'alphabetic'; let y = y0;
    for (const [t, px0, col, bold, gap] of r) { let px = px0; const w = wide(t, px, bold); if (w > maxW) px *= maxW / w; font(px, bold); g.fillStyle = col; g.fillText(t, x, y); y += px0 * 1.3 + gap; }
    g.restore();
  };
})();
