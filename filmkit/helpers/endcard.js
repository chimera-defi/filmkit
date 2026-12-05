// Standard end card. The engine calls FK.endcard(g, T, o) over the last o.seconds of the film (at most 40% of its length) when timeline.json has an "endcard"
// object (`filmkit new` writes one; "endcard": false opts out). o: { seconds = 4, title = 'FilmKit', lines = [one per credited model],
// repo = 'github.com/chimera-defi/filmkit', org = 'Chimeric Labs' }. No disclaimer line: credit the models, nothing else.
(() => {
  const FK = window.FK;
  FK.endcard = (g, T, o = {}) => {
    const W = FK.W, H = FK.H, D = FK.TL.duration, n = Math.min(o.seconds ?? 4, D * 0.4), a = FK.clamp((T - (D - n)) / 0.5); if (a <= 0) return;
    const portrait = H > W, sz = portrait ? W * 0.062 : W * 0.0285, x = (portrait ? 56 : 84) * 1.4, maxW = W - x - (portrait ? 56 : 84);
    const font = (px, bold) => { g.font = `${bold ? 900 : 700} ${px}px Inter, sans-serif`; };
    const wide = (s, px, bold) => { font(px, bold); return g.measureText(s).width; };
    const text = (s, px, col, bold) => { const w = wide(s, px, bold); if (w > maxW) px *= maxW / w; font(px, bold); g.fillStyle = col; g.fillText(s, x, y); y += px * 1.3; };
    const wrap = s => { const out = []; let cur = ''; for (const w of s.split(' ')) { if (cur && wide(cur + ' ' + w, sz) > maxW) { out.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w; } return [...out, cur]; };
    g.save(); g.globalAlpha = a * 0.9; g.fillStyle = '#08080a'; g.fillRect(0, 0, W, H); g.globalAlpha = a;
    g.textAlign = 'left'; g.textBaseline = 'alphabetic'; let y = H * (portrait ? 0.34 : 0.26);
    text(o.title ?? 'FilmKit', sz * 2.3, '#ff5a1f', true); y += sz * 0.4;
    for (const l of o.lines || []) for (const p of wrap(l)) text(p, sz, '#f4f1ea');
    y += sz * 0.8;
    text(o.repo ?? 'github.com/chimera-defi/filmkit', sz * 1.1, '#f4f1ea', true); text(o.org ?? 'Chimeric Labs', sz * 1.1, '#ff5a1f', true);
    g.restore();
  };
})();
