// wall.js: the whole film is one shot. A pile of stickers on brushed steel, a camera that snaps to every slap, a corner caption with
// a running counter, a pull-back that shows the wall, and a credits card. Everything is a pure function of T (seconds).
(() => {
  const D = window.WALL, W = D.W, H = D.H, portrait = H > W, TAU = Math.PI * 2;
  const ITEMS = D.items, ARTS = [...new Set(ITEMS.filter(i => i.art).map(i => i.art))];
  const STAGE = { hook: ['Everything in FilmKit', 0], tools: ['16 tools', 16], new: ['New in FilmKit', 12], looks: ['29 looks, one mug', 29], finish: ['5 sticker styles', 5] };
  const FS = portrait ? W * .074 : W * .052, M = portrait ? 56 : 84;
  let ST = null, SLAB = null;
  const zoomOf = it => ({ hook: portrait ? .84 : 1.0, tools: 1.22, new: 1.25, looks: 1.3 + .3 * it.idx / it.n, finish: 1.3 }[it.stage]) * (portrait ? .9 : 1);
  const tgt = (it, z) => [it.x - (portrait ? 0 : .06 * W) / z, it.y - (portrait ? .05 * H : .06 * H) / z];
  function cam(T) { // [cx, cy, zoom] at T: a hard snap to each new slap (ease-out over <= 0.2 s), then the pull-back
    let k = -1; for (let i = 0; i < ITEMS.length && ITEMS[i].t <= T; i++) k = i;
    const at = i => { const it = ITEMS[Math.max(0, i)], z = zoomOf(it); let [x, y] = tgt(it, z);
      if (portrait && it.stage === 'hook') { const hs = ITEMS.slice(0, Math.max(0, i) + 1); x = hs.reduce((a, o) => a + o.x, 0) / hs.length; y = hs.reduce((a, o) => a + o.y, 0) / hs.length; } return [x, y, z]; };
    let [x, y, z] = at(k);
    if (k > 0) { const gap = ITEMS[k].t - ITEMS[k - 1].t, d = Math.min(.2, gap * .9), e = FK.ease.out3(FK.clamp((T - ITEMS[k].t) / d)), p = at(k - 1);
      x = FK.lerp(p[0], x, e); y = FK.lerp(p[1], y, e); z = FK.lerp(p[2], z, e); }
    if (T >= D.pull) { const e = FK.ease.inOut3(FK.clamp((T - D.pull) / 2.4)), p = at(ITEMS.length - 1), fz = D.fit;
      const dr = T - D.pull; x = FK.lerp(p[0], D.cx, e) + FK.noise(T * .5, 1, 4) * 12 * e; y = FK.lerp(p[1], D.cy, e) + FK.noise(T * .5, 2, 4) * 8 * e; z = FK.lerp(p[2], fz, e) * (1 + .03 * Math.max(0, dr - 2.4)); }
    return [x, y, z];
  }
  function slab() { // brushed steel tile (1024 px), seeded streaks
    const c = FK.mk(1024, 1024), g = c.getContext('2d'); g.fillStyle = '#1a1b1f'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 1400; i++) { const y = FK.hash(i, 1) * 1024, x = FK.hash(i, 2) * 1024, l = 120 + FK.hash(i, 3) * 700, a = .015 + .05 * FK.hash(i, 4);
      g.strokeStyle = FK.hash(i, 5) > .5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a * 2})`; g.lineWidth = 1 + FK.hash(i, 6) * 1.5;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y); g.stroke(); if (x + l > 1024) { g.beginPath(); g.moveTo(x - 1024, y); g.lineTo(x + l - 1024, y); g.stroke(); } }
    return c;
  }
  const text = (g, s, x, y, px, o = {}) => { g.font = `${o.it ? 'italic ' : ''}900 ${px}px Inter, sans-serif`; g.textAlign = o.al || 'left'; g.textBaseline = 'alphabetic';
    g.shadowColor = 'rgba(0,0,0,.65)'; g.shadowBlur = px * .35; g.shadowOffsetY = px * .06; g.fillStyle = o.col || '#f4f1ea'; g.fillText(s, x, y); g.shadowColor = 'transparent'; };
  function hud(g, T) {
    let k = -1; for (let i = 0; i < ITEMS.length && ITEMS[i].t <= T; i++) k = i; const it = ITEMS[Math.max(k, 0)];
    const a = 1 - FK.prog(T, D.pull, D.pull + .25);
    if (a > 0) {
      const [cap, n] = STAGE[it.stage]; const u = T - it.t, first = it.idx === 0 && it.stage !== 'hook' ? FK.clamp(u / .12) : 1;
      const sc = g.createRadialGradient(0, 0, 0, 0, 0, W * .62); sc.addColorStop(0, 'rgba(8,8,10,.86)'); sc.addColorStop(.55, 'rgba(8,8,10,.55)'); sc.addColorStop(1, 'rgba(8,8,10,0)');
      g.save(); g.globalAlpha = a; g.fillStyle = sc; g.fillRect(0, 0, W, H);
      const rise = (1 - FK.ease.out3(first)) * FS * .5; g.globalAlpha = a * first; text(g, cap, M, M + FS * .9 + rise, FS);
      g.globalAlpha = a;
      if (n) { const pop = 1 + .22 * Math.exp(-Math.max(0, u) * 12), px = FS * 1.5; g.save(); g.translate(M, M + FS * 2.5); g.scale(pop, pop);
        text(g, String(it.idx + 1), 0, 0, px, { col: '#ff5a1f' }); g.font = `900 ${px}px Inter`; const w = g.measureText(String(it.idx + 1)).width; text(g, '/' + n, w + 8, 0, px * .7, { col: 'rgba(244,241,234,.8)' }); g.restore(); }
      g.restore();
    }
    const b = FK.prog(T, D.pull + 2.6, D.pull + 2.8) * (1 - FK.prog(T, D.end - .1, D.end + .2));
    if (b > 0) { const s = portrait ? ['Make a film', 'in code.'] : ['Make a film in code.']; g.save(); g.globalAlpha = b;
      const sc = g.createLinearGradient(0, H, 0, H * .62); sc.addColorStop(0, 'rgba(8,8,10,.92)'); sc.addColorStop(.5, 'rgba(8,8,10,.8)'); sc.addColorStop(1, 'rgba(8,8,10,0)'); g.fillStyle = sc; g.fillRect(0, H * .55, W, H * .45);
      s.forEach((l, i) => text(g, l, W / 2, H - 165 * (W / (portrait ? 1080 : 1920)) - (s.length - 1 - i) * FS * 1.15 * 1.5, FS * 1.5, { al: 'center' })); g.restore(); }
  }
  function credits(g, T) {
    const a = FK.prog(T, D.end, D.end + .5), e = 1 - FK.prog(T, D.dur - .4, D.dur); if (a <= 0) return;
    g.save(); g.globalAlpha = a * .9; g.fillStyle = '#08080a'; g.fillRect(0, 0, W, H); g.globalAlpha = a * e;
    const L = [['FilmKit', 1.9, '#ff5a1f'], ['Film, code and direction: Claude Sonnet 5.5', .62], ['Mug art: GPT Image 2', .62], ['Stickers, camera and sound: drawn and synthesised in code', .62], ['Not affiliated with any tool shown.', .5]];
    const sz = portrait ? W * .062 : W * .0285; let y = H * (portrait ? .4 : .3);
    L.forEach(([s, f, col], i) => { const px = sz * (f > 1 ? 2.3 : 1) * (portrait && f < 1 ? .86 : 1); const wrap = portrait && px * s.length * .55 > W - 2 * M;
      const parts = wrap ? [s.slice(0, s.lastIndexOf(' ', s.length / 2)), s.slice(s.lastIndexOf(' ', s.length / 2) + 1)] : [s];
      parts.forEach(p => { text(g, p, M * 1.4, y, px, { col: col || (i === 4 ? 'rgba(244,241,234,.65)' : '#f4f1ea') }); y += px * 1.3; }); y += px * (f > 1 ? .5 : .25); });
    g.restore();
  }
  FK.shot({ id: 'wall', assets: ARTS, draw(g, T) {
    if (!ST) { ST = ITEMS.map(it => FK.sticker.build(it)); SLAB = g.createPattern(slab(), 'repeat'); }
    const [cx, cy, z] = cam(T); g.fillStyle = '#16171a'; g.fillRect(0, 0, W, H);
    // camera shake on every landing (deterministic), stronger for the big ones
    let sh = 0; { const u = T - (D.pull + 2.4) - .12; if (u > 0 && u < .3) sh = Math.exp(-u * 16) * 14; } for (const it of ITEMS) { const u = T - it.t - .12; if (u > 0 && u < .3) sh = Math.max(sh, Math.exp(-u * 16) * (it.big > 1 ? 16 : 9)); }
    const sx = FK.noise(T * 40, 1, 2) * sh, sy = FK.noise(T * 40, 2, 3) * sh;
    // slab, parallax at 0.55 of the camera
    g.save(); const m = new DOMMatrix().translate(-cx * .55 + W / 2, -cy * .55 + H / 2).scale(1.4); SLAB.setTransform(m); g.fillStyle = SLAB; g.fillRect(0, 0, W, H);
    const lx = ((T * .16) % 1.6 - .3) * W, lg = g.createLinearGradient(lx - 420, 0, lx + 420, H * .5); lg.addColorStop(0, 'rgba(255,214,160,0)'); lg.addColorStop(.5, 'rgba(255,214,160,.07)'); lg.addColorStop(1, 'rgba(255,214,160,0)');
    g.fillStyle = lg; g.fillRect(0, 0, W, H); g.restore();
    g.save(); g.translate(W / 2 + sx, H / 2 + sy); g.scale(z, z); g.translate(-cx, -cy);
    const vw = W / z / 2 + 480, vh = H / z / 2 + 480; let newer = 0;
    const pullE = FK.prog(T, D.pull, D.pull + 1.0);
    for (let i = ITEMS.length - 1; i >= 0; i--) { if (ITEMS[i].t <= T) ST[i]._rank = newer++; }
    const wave = D.pull + 2.5;
    ITEMS.forEach((it, i) => { if (it.t > T || Math.abs(it.x - cx) > vw || Math.abs(it.y - cy) > vh) return;
      const st = ST[i], dim = Math.min(.42, .07 * Math.max(0, st._rank - 2)) * (1 - pullE);
      FK.sticker.draw(g, st, T, { dim });
      if (T > wave) { const gp = (T - wave - ((it.x - D.bbox[0]) / (D.bbox[2] - D.bbox[0]) * .8 + (it.y - D.bbox[1]) / (D.bbox[3] - D.bbox[1]) * .4) * 1.6); // glint wave across the wall
        if (gp > 0 && gp < .5 && it.finish !== 'holo') { g.save(); g.translate(it.x, it.y); g.rotate(it.rot * Math.PI / 180); g.globalCompositeOperation = 'lighter'; g.globalAlpha = .35 * Math.sin(gp / .5 * Math.PI); g.drawImage(st.sil, -st.w / 2, -st.h / 2, st.w, st.h); g.restore(); } }
    });
    const rs = D.pull + 2.4; if (T >= rs) { const st0 = ST[0], c0 = Object.assign({}, st0, { it: Object.assign({}, st0.it, { t: rs }) }); FK.sticker.draw(g, c0, T, { dim: 0 }); }
    g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, H * .55, W / 2, H / 2, H * 1.15); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.35)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    hud(g, T); credits(g, T);
  } });
})();
