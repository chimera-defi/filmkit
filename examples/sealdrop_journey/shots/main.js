// main.js: one shot. A paper map, a camera that snaps stop to stop along a red route, one painted object slapped down per country,
// then a wall of every object and one last line. Everything is a pure function of T (seconds).
(() => {
  const D = window.SD, W = D.W, H = D.H, S = D.stops, N = S.length, TAU = Math.PI * 2;
  const PAPER = '#efe6d2', INK = '#1d1915', RED = '#d6392b', TEAL = '#2b7c76', LANDC = '#e6d3a8';
  const Z = 2.2, ANCH = [W / 2, H * .56];       // zoom on a stop; where the pin sits on screen
  const ARTS = [...new Set([...S.flatMap(s => s.objs.map(o => o.art)), ...D.wall.map(w => w.art)])];
  let LAND = null, GRAIN = null;
  const clamp = FK.clamp, lerp = FK.lerp, out3 = FK.ease.out3;
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const dm = (a, b) => Math.min(.85, .3 + dist(a, b) / 5200);       // length of the hop into a stop
  // camera [x, y, zoom] at T
  function cam(T) {
    let k = 0; for (let i = 0; i < N; i++) if (S[i].t <= T) k = i;
    const here = S[k], breathe = 1 + .035 * clamp((T - here.t) / here.d);
    const at = s => [s.x, s.y - (ANCH[1] - H / 2) / Z, Z];
    if (k + 1 < N) { const nx = S[k + 1], m = dm(here, nx), u = (T - (nx.t - m)) / m;
      if (u > 0) { const e = FK.ease.inOut3(clamp(u)), a = at(here), b = at(nx), far = clamp(dist(here, nx) / 900);
        return [lerp(a[0], b[0], e), lerp(a[1], b[1], e), lerp(Z * breathe, Z, e) * (1 - .55 * far * Math.sin(Math.PI * e))]; } }
    const a = at(here); return [a[0], a[1], Z * breathe];
  }
  const arc = (a, b, u) => { // quadratic arc between two map points, lifted; point at fraction u
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2 - Math.min(260, dist(a, b) * .22);
    return [(1 - u) * (1 - u) * a.x + 2 * (1 - u) * u * mx + u * u * b.x, (1 - u) * (1 - u) * a.y + 2 * (1 - u) * u * my + u * u * b.y]; };
  function grain() { const c = FK.mk(512, 512), g = c.getContext('2d'); g.fillStyle = PAPER; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 5200; i++) { const x = FK.hash(i, 1) * 512, y = FK.hash(i, 2) * 512, a = .02 + .07 * FK.hash(i, 3);
      g.fillStyle = FK.hash(i, 4) > .5 ? `rgba(90,60,30,${a})` : `rgba(255,255,255,${a * 1.4})`; g.fillRect(x, y, 1 + FK.hash(i, 5) * 2, 1 + FK.hash(i, 6) * 2); }
    return c; }
  const text = (g, s, x, y, px, o = {}) => { g.font = `${o.it ? 'italic ' : ''}900 ${px}px Inter, sans-serif`; g.textAlign = o.al || 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = o.col || INK; g.fillText(s, x, y); };
  function stamp(g, o, T, sc0, dim, z, fade = 1) { // a die-cut object landing (slap: 1.5 -> .92 -> 1)
    const u = T - o.t; if (u < 0) return; const im = FK.A[o.art].el; let w = o.w * sc0, h = w * im.height / im.width; if (h > w * 1.05) { h = w * 1.05; w = h * im.width / im.height; }
    const e = u < .1 ? lerp(1.55, .92, FK.ease.out(u / .1)) : u < .22 ? lerp(.92, 1, (u - .1) / .12) : 1;
    const a = clamp(u / .05) * fade;
    g.save(); g.translate(o.X, o.Y); g.rotate(o.rot * Math.PI / 180 + (u < .3 ? Math.exp(-u * 14) * .06 * (o.rot < 0 ? -1 : 1) : 0)); g.scale(e / z, e / z); g.globalAlpha = a;
    const lift = u < .1 ? 1 : 1 - clamp((u - .1) / .12) * .75;
    g.shadowColor = 'rgba(30,20,10,.38)'; g.shadowBlur = 16 * lift + 5; g.shadowOffsetX = 5; g.shadowOffsetY = 9 * lift + 5;
    g.drawImage(im, -w / 2, -h / 2, w, h); g.shadowColor = 'transparent';
    if (dim > 0) { g.globalCompositeOperation = 'source-atop'; g.fillStyle = `rgba(239,230,210,${dim})`; g.fillRect(-w / 2, -h / 2, w, h); } // a small dim on the older ones
    g.restore();
    if (u < .35) { g.save(); g.translate(o.X, o.Y); g.strokeStyle = `rgba(29,25,21,${.5 * (1 - u / .35)})`; g.lineWidth = 5 / z; g.beginPath(); g.arc(0, 0, (w * .5 + u * 560) / z, 0, TAU); g.stroke(); g.restore(); }
  }
  function drawMap(g, T, cx, cy, z) {
    g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-cx, -cy);
    g.strokeStyle = 'rgba(29,25,21,.08)'; g.lineWidth = 1 / z; g.beginPath(); // graticule every 15 degrees
    for (let lo = -180; lo <= 180; lo += 15) { g.moveTo((lo + 180) * 10, 0); g.lineTo((lo + 180) * 10, 1680); }
    for (let la = -90; la <= 90; la += 15) { g.moveTo(0, (84 - la) * 10); g.lineTo(3600, (84 - la) * 10); } g.stroke();
    g.fillStyle = 'rgba(43,124,118,.5)'; g.save(); g.translate(-5 / z * 1.6, -4 / z * 1.6); g.globalCompositeOperation = 'multiply'; g.fill(LAND); g.restore(); // teal plate, off register
    g.fillStyle = LANDC; g.fill(LAND); g.strokeStyle = INK; g.lineWidth = 1.5 / z; g.lineJoin = 'round'; g.stroke(LAND);
    // route and pins
    for (let i = 1; i < N; i++) { const a = S[i - 1], b = S[i], m = dm(a, b), p = clamp((T - (b.t - m)) / m); if (p <= 0) continue; const e = FK.ease.inOut3(p);
      g.beginPath(); for (let s = 0; s <= 40; s++) { const [x, y] = arc(a, b, e * s / 40); s ? g.lineTo(x, y) : g.moveTo(x, y); }
      g.setLineDash([14 / z, 9 / z]); g.strokeStyle = RED; g.lineWidth = 5 / z; g.lineCap = 'round'; g.stroke(); g.setLineDash([]);
      if (p < 1) { const [hx, hy] = arc(a, b, e); g.fillStyle = RED; g.beginPath(); g.arc(hx, hy, 11 / z, 0, TAU); g.fill(); } }
    S.forEach((s, i) => { const u = T - s.t; if (u < 0 && !(i === 0)) return; const uu = Math.max(u, 0);
      const pop = 1 + .8 * Math.exp(-uu * 9) * (u < .8 ? 1 : 0);
      if (u >= 0 && u < .7) { g.strokeStyle = `rgba(214,57,43,${.8 * (1 - u / .7)})`; g.lineWidth = 4 / z; g.beginPath(); g.arc(s.x, s.y, (14 + u * 150) / z, 0, TAU); g.stroke(); }
      g.fillStyle = PAPER; g.beginPath(); g.arc(s.x, s.y, 14 * pop / z, 0, TAU); g.fill(); g.fillStyle = RED; g.beginPath(); g.arc(s.x, s.y, 9 * pop / z, 0, TAU); g.fill(); });
    // objects: attached to the map at the stop, sized in screen pixels
    const newest = []; S.forEach((s, i) => s.objs.forEach(o => { if (o.t <= T) newest.push([o.t, i, o]); })); newest.sort((a, b) => a[0] - b[0]);
    newest.forEach(([t, i, o], r) => { const s = S[i]; o.X = s.x + o.dx / Z; o.Y = s.y + o.dy / Z - ((ANCH[1] - H / 2)) / Z * 0 + 0; let cur = 0; for (let q = 0; q < N; q++) if (S[q].t <= T) cur = q; if (i >= cur - 1) stamp(g, o, T, 1, 0, z, i === cur ? 1 : 1 - FK.prog(T, S[cur].t - dm(S[cur - 1], S[cur]), S[cur].t + .25)); });
    g.restore();
  }
  function hud(g, T) {
    let k = 0; for (let i = 0; i < N; i++) if (S[i].t <= T) k = i; const s = S[k], u = T - s.t, FS = W * .082, M = 64;
    const a = 1 - FK.prog(T, D.tWall - .05, D.tWall + .1);
    if (a <= 0) return; g.save(); g.globalAlpha = a;
    const sc = g.createLinearGradient(0, 0, 0, H * .3); sc.addColorStop(0, 'rgba(239,230,210,.96)'); sc.addColorStop(.7, 'rgba(239,230,210,.8)'); sc.addColorStop(1, 'rgba(239,230,210,0)'); g.fillStyle = sc; g.fillRect(0, 0, W, H * .3);
    if (T < 2.3) { text(g, '12 COUNTRIES', M, M + FS * 1.0, FS * 1.18); text(g, 'ONE TRIP', M, M + FS * 2.15, FS * 1.18, { col: RED }); }
    else { const first = clamp(u / .14), rise = (1 - out3(first)) * FS * .5; g.globalAlpha = a * first;
      const words = s.name.split(' '), lines = s.name.length > 12 ? [words.slice(0, Math.ceil(words.length / 2)).join(' '), words.slice(Math.ceil(words.length / 2)).join(' ')] : [s.name];
      const fs = s.name.length > 12 ? FS * .92 : Math.min(FS * 1.12, FS * 8.2 / Math.max(8, s.name.length)); lines.forEach((l, i) => text(g, l, M, M + fs * (1.0 + i * 1.05) + rise, fs));
      g.globalAlpha = a; const pop = 1 + .25 * Math.exp(-Math.max(0, u) * 12), px = FS * 1.5; g.save(); g.translate(W - M, M + px * .95); g.scale(pop, pop);
      g.font = `900 ${px * .55}px Inter`; const tot = '/' + N, tw = g.measureText(tot).width; text(g, tot, 0, 0, px * .55, { al: 'right', col: 'rgba(29,25,21,.55)' }); text(g, String(k + 1), -tw, 0, px, { al: 'right', col: RED }); g.restore(); }
    g.restore();
  }
  function wall(g, T) {
    const u0 = T - D.tWall; g.fillStyle = PAPER; g.fillRect(0, 0, W, H); g.drawImage(GRAIN, 0, 0, W, H);
    const items = D.wall.filter(w => w.t <= T), n = items.length;
    let sh = 0; for (const w of items) { const u = T - w.t; if (u < .25) sh = Math.max(sh, Math.exp(-u * 14) * 5); }
    g.save(); g.translate(FK.noise(T * 40, 1, 2) * sh, FK.noise(T * 40, 2, 3) * sh); const zz = 1 + .07 * clamp((T - D.tWall) / (D.end - D.tWall)); g.translate(W / 2, H / 2); g.scale(zz, zz); g.translate(-W / 2, -H * .46);
    items.forEach(w => { const o = { art: w.art, t: w.t, X: w.x, Y: w.y, w: w.w, rot: w.rot }; stamp(g, o, T, 1, 0, 1); });
    g.restore();
    const b = FK.prog(T, D.tLine, D.tLine + .25) * (1 - FK.prog(T, D.end - .1, D.end + .2));
    if (b > 0) { g.save(); g.globalAlpha = b; const bg = g.createLinearGradient(0, H * .62, 0, H * .8); bg.addColorStop(0, 'rgba(239,230,210,0)'); bg.addColorStop(.3, 'rgba(239,230,210,.94)'); bg.addColorStop(1, 'rgba(239,230,210,.97)'); g.fillStyle = bg; g.fillRect(0, H * .6, W, H * .4);
      const FS = W * .09; text(g, 'Everything you', W / 2, H - 200 - FS * 1.12, FS, { al: 'center' }); text(g, 'carried home.', W / 2, H - 200, FS, { al: 'center', col: RED }); g.restore(); }
  }
  FK.shot({ id: 'main', assets: ARTS, draw(g, T) {
    if (!LAND) { LAND = new Path2D(window.LAND); GRAIN = grain(); }
    if (T >= D.tWall) { wall(g, T); return; }
    let [cx, cy, z] = cam(T), sh = 0;
    for (const s of S) for (const o of s.objs) { const u = T - o.t; if (u > 0 && u < .3) sh = Math.max(sh, Math.exp(-u * 15) * (o === s.objs[0] ? 12 : 7)); }
    g.fillStyle = PAPER; g.fillRect(0, 0, W, H);
    g.save(); g.translate(FK.noise(T * 40, 1, 2) * sh, FK.noise(T * 40, 2, 3) * sh);
    drawMap(g, T, cx, cy, z); g.restore();
    g.save(); g.globalAlpha = .55; g.globalCompositeOperation = 'multiply'; g.drawImage(GRAIN, (Math.floor(T * 12) % 5) * 37, 0, 400, 500, 0, 0, W, H); g.restore(); // paper grain on top, alive at 12 fps
    const vg = g.createRadialGradient(W / 2, H / 2, H * .5, W / 2, H / 2, H * .95); vg.addColorStop(0, 'rgba(60,40,20,0)'); vg.addColorStop(1, 'rgba(60,40,20,.22)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    hud(g, T);
  } });
})();
