// vox-map: the engraved paper map. Equirectangular (x * cos mid-lat), Chaikin coasts, pre-rendered once, 4 mips.
// Mips are canvas halvings (the brief used cv2 INTER_AREA). Style brief credited in docs/styles/vox-map.
(() => {
  const FK = window.FK, V = (FK.vox_ = FK.vox_ || {});
  const chaikin = (p, n, closed) => {
    for (; n > 0; n--) {
      const o = closed ? [] : [p[0]], m = closed ? p.length : p.length - 1;
      for (let i = 0; i < m; i++) {
        const a = p[i], b = p[(i + 1) % p.length];
        o.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]);
      }
      if (!closed) o.push(p[p.length - 1]);
      p = o;
    }
    return p;
  };
  V.chaikin = chaikin;
  V.map = (S, T, W, H) => {
    const m = S.map, M = T.map, [lo0, la0, lo1, la1] = m.bounds, mid = ((la0 + la1) / 2) * Math.PI / 180, C = T.palette;
    const Wm = m.width || M.width, k = Wm / ((lo1 - lo0) * Math.cos(mid)), kx = k * Math.cos(mid), Hm = Math.round((la1 - la0) * k);
    const P = (lon, lat) => [(lon - lo0) * kx, (la1 - lat) * k];
    // hand-drawn rings: closing corners off the map are pushed far out before smoothing, so no fake coast is rounded into view.
    // Natural Earth rings (ne) are real coasts and stay put; their edges on lon +-180 (cut) are not stroked, so each ring
    // also keeps open runs (l.runs) for the coast lines.
    const poly = (ll, ne) => chaikin(ll.map(([a, b]) => {
      const [x, y] = P(a, b);
      return ne ? [x, y] : [x + (x < 1 ? -3000 : x > Wm - 1 ? 3000 : 0), y + (y < 1 ? -3000 : y > Hm - 1 ? 3000 : 0)];
    }), M.chaikin, true);
    const runs = l => {
      const n = l.pts.length, cut = new Set(l.cut), out = [], s0 = (l.cut[0] + 1) % n; let cur = [];
      for (let j = 0; j < n; j++) { const i = (s0 + j) % n; cur.push(P(...l.pts[i])); if (cut.has(i)) { if (cur.length > 1) out.push(chaikin(cur, M.chaikin, false)); cur = []; } }
      return out;
    };
    const land = m.land.map(l => ({ ...l, p: poly(l.pts, l.ne), runs: l.cut && l.cut.length ? runs(l) : null }));
    const R = Object.create(null), RG = Object.create(null), coast = land.filter(l => !l.region); // region: a featured outline only (no coast)
    land.forEach(l => { R[l.name] = l; const b = String(l.name).split('#')[0]; (RG[b] = RG[b] || []).push(l); });
    const path = (g, ps, close = true) => ps.forEach(p => {
      p.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
      if (close) g.closePath();
    });
    const coastPath = g => { path(g, coast.filter(l => !l.runs).map(l => l.p)); path(g, coast.flatMap(l => l.runs || []), false); };
    const build = () => {
      const c = FK.mk(Wm, Hm), g = c.getContext('2d'), ink = C.ink, board = C.board;
      const stroke = (w, col, dash = []) => { g.lineWidth = w; g.strokeStyle = col; g.setLineDash(dash); g.stroke(); };
      g.fillStyle = board; g.fillRect(0, 0, Wm, Hm); g.lineJoin = 'round'; g.lineCap = 'round';
      g.beginPath(); // wavy horizontal lines every 22 px
      for (let j = 0, y = 0; y < Hm + M.wave; j++, y += M.wave) {
        for (let x = 0; x <= Wm; x += 12) { const yy = y + 3.2 * Math.sin(x / 41 + j * 1.9) + 1.6 * Math.sin(x / 17 + j); x ? g.lineTo(x, yy) : g.moveTo(x, yy); }
      }
      stroke(2.4, ink);
      g.beginPath(); coastPath(g); // 4 coast-parallel lines: wide ink stroke, then a narrower board stroke
      g.lineWidth = 2 * (M.sea[3] + 10); g.strokeStyle = board; g.stroke();
      for (const d of [...M.sea].reverse()) { stroke(2 * d + M.sea_line, ink); stroke(2 * d - M.sea_line, board); }
      g.fillStyle = board; g.beginPath(); path(g, land.map(l => l.p)); g.fill(); // land
      g.save(); g.clip();
      g.beginPath(); // land hatch: diagonal every 22 px
      for (let o = -Hm; o < Wm; o += M.hatch) { g.moveTo(o, 0); g.lineTo(o + Hm, Hm); }
      stroke(1.8, ink);
      g.beginPath(); path(g, land.filter(l => l.featured).map(l => l.p)); g.clip(); // featured: cross-hatch every 13 px
      g.beginPath();
      for (let o = -Hm; o < Wm; o += M.cross) { g.moveTo(o, 0); g.lineTo(o + Hm, Hm); g.moveTo(o + Hm, 0); g.lineTo(o, Hm); }
      stroke(1.6, ink);
      g.restore();
      g.fillStyle = ink; g.beginPath(); // dotted graticule every 10 degrees
      for (let lo = Math.ceil(lo0 / M.grat) * M.grat; lo <= lo1; lo += M.grat) {
        for (let y = 0; y < Hm; y += 16) g.rect(P(lo, 0)[0] - 1.5, y, 3, 3);
      }
      for (let la = Math.ceil(la0 / M.grat) * M.grat; la <= la1; la += M.grat) {
        for (let x = 0; x < Wm; x += 16) g.rect(x, P(0, la)[1] - 1.5, 3, 3);
      }
      g.fill();
      g.beginPath(); coastPath(g); stroke(M.coast, ink); // coastline
      for (const b of m.borders || []) { if (b.length < 2) continue; g.beginPath(); path(g, [chaikin(b.map(([a, c2]) => P(a, c2)), 2, false)], false); stroke(M.border, ink, M.dash); }
      g.setLineDash([]); // borders are the only dashed element; the rose and labels are solid
      if (m.compass) compass(g, ...P(...m.compass), ink, board);
      g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'middle';
      for (const l of m.labels || []) {
        const [x, y] = P(l.lon, l.lat);
        g.save(); g.translate(x, y); g.rotate(((l.rot || 0) * Math.PI) / 180);
        g.font = `${l.italic ? 'italic ' : ''}${l.size || 36}px "${T.fonts.serif}"`; g.letterSpacing = (l.size || 36) * 0.28 + 'px';
        g.fillText(l.text, 0, 0); g.restore();
      }
      g.letterSpacing = '0px';
      return c;
    };
    const compass = (g, x, y, ink, board) => { // one rose in open sea
      g.save(); g.translate(x, y); g.lineWidth = 3; g.strokeStyle = ink;
      for (const r of [150, 118, 38]) { g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); }
      for (let i = 0; i < 16; i++) {
        const a = (i * Math.PI) / 8, big = i % 4 === 0, r = big ? 210 : i % 2 ? 90 : 130, w = 0.17;
        for (const s of [-1, 1]) {
          g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); g.lineTo(Math.cos(a + s * w) * 38, Math.sin(a + s * w) * 38);
          g.closePath(); g.fillStyle = s > 0 ? ink : board; g.fill(); g.stroke();
        }
      }
      g.fillStyle = ink; g.font = `bold 56px "${T.fonts.serif}"`; g.textAlign = 'center'; g.fillText('N', 0, -250); g.restore();
    };
    let mips;
    const level = z => FK.clamp(Math.floor(Math.log2(1 / z) + M.mip_bias), 0, M.mips - 1);
    return {
      Wm, Hm, P, land, region: n => R[n],
      cam(k0) { // clamp: the view never shows past the map edge
        const hw = W / 2 / k0.z, hh = H / 2 / k0.z, cl = (v, h, n) => (n > 2 * h ? FK.clamp(v, h, n - h) : n / 2);
        const [x, y] = P(k0.lon, k0.lat), c = { x: cl(x, hw, Wm), y: cl(y, hh, Hm), z: k0.z };
        c.s = (lon, lat) => { const [a, b] = P(lon, lat); return [(a - c.x) * c.z + W / 2, (b - c.y) * c.z + H / 2]; };
        return c;
      },
      draw(g, c) {
        if (!mips) { mips = [build()]; for (let i = 1; i < M.mips; i++) { const a = mips[i - 1], b = FK.mk(a.width >> 1, a.height >> 1), x = b.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(a, 0, 0, b.width, b.height); mips.push(b); } }
        g.fillStyle = C.board; g.fillRect(0, 0, W, H); g.imageSmoothingQuality = 'high';
        g.drawImage(mips[level(c.z)], W / 2 - c.x * c.z, H / 2 - c.y * c.z, Wm * c.z, Hm * c.z);
      },
      sweep(g, c, name, u) { // yellow multiply at 90 %, revealed south to north
        const ls = RG[name] || (R[name] ? [R[name]] : null); if (!ls) throw new Error('unknown region ' + name);
        const ps = ls.map(l => l.p).filter(p => p.length); if (!ps.length) return;
        const ys = ps.flatMap(p => p.map(q => q[1])), y0 = Math.max(0, Math.min(...ys)), y1 = Math.min(Hm, Math.max(...ys)), top = y1 - u * (y1 - y0);
        g.save(); g.translate(W / 2 - c.x * c.z, H / 2 - c.y * c.z); g.scale(c.z, c.z);
        g.beginPath(); g.rect(-9e3, top, 3e4, 9e3); g.clip();
        g.globalCompositeOperation = 'multiply'; g.globalAlpha = T.anim.yellow_mult; g.fillStyle = C.yellow;
        g.beginPath(); path(g, ps); g.fill(); g.restore();
      },
    };
  };
})();
