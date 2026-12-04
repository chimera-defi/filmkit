// Paper-cut shadow theatre for shots M_c and M0. Layers are cut shapes cached once (shadow + lit rim baked in), then swayed per frame.
// THEATRE.back(g,t): lit translucent sheet + far hills/pagoda + bamboo + ground. THEATRE.front(g,t): foreground grass, frame, lanterns, grain, vignette.
// THEATRE.sway(t): figure-plane offset. Deterministic in t (FK.hash / FK.noise only).
(() => {
  const FK = window.FK, W = 1080, H = 1350, TAU = Math.PI * 2, hs = FK.hash, PAD = 120;
  const cache = {};
  // build a cut-paper layer: draw(x, colour) paints shapes; baked: soft shadow lower-right, light rim upper-left
  const layer = (name, draw, o) => {
    if (cache[name]) return cache[name];
    const c = FK.mk(W + 2 * PAD, H), x = c.getContext('2d');
    x.translate(PAD, 0);
    x.save(); x.shadowColor = o.sh || 'rgba(70,28,4,.42)'; x.shadowBlur = o.blur || 12; x.shadowOffsetX = o.dx || 9; x.shadowOffsetY = o.dy || 12;
    draw(x, o.tint); x.restore();
    x.save(); x.globalCompositeOperation = 'destination-over'; x.translate(-2.4, -2.4); draw(x, o.rim || 'rgba(255,236,176,.85)'); x.restore();
    return (cache[name] = c);
  };
  const poly = (x, pts) => { x.beginPath(); pts.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); x.closePath(); x.fill(); };
  const ridge = (x, base, amp, seed, step) => { // scissor-cut ridge, straight segments
    const pts = [[-PAD, H + 10]];
    for (let X = -PAD, i = 0; X <= W + PAD + step; X += step, i++) pts.push([X, base - amp * (0.15 + 0.85 * hs(i, seed))]);
    pts.push([W + PAD + step, H + 10]); poly(x, pts);
  };
  const leaf = (x, px, py, ang, len, wd) => {
    x.save(); x.translate(px, py); x.rotate(ang); x.beginPath(); x.moveTo(0, 0);
    x.quadraticCurveTo(len * 0.5, -wd, len, 0); x.quadraticCurveTo(len * 0.5, wd * 0.6, 0, 0); x.fill(); x.restore();
  };
  const bamboo = (x, bx, top, bot, w, seed, side) => {
    for (let y = top, i = 0; y < bot; i++) {
      const seg = 150 + hs(i, seed) * 60; x.fillRect(bx - w / 2, y, w, Math.min(seg - 5, bot - y));
      x.fillRect(bx - w / 2 - 3, y + seg - 8, w + 6, 5);
      if (i % 2 === 1 && y > 500) for (let k = 0; k < 3; k++) leaf(x, bx, y + seg - 6, side * (-0.35 + k * 0.42 + hs(i, k + seed) * 0.2) + (side < 0 ? Math.PI : 0), 120 + hs(i, k) * 90, 17);
      y += seg;
    }
  };
  const FAR = (x, c) => {
    x.fillStyle = c; ridge(x, 1010, 330, 3, 110); ridge(x, 1060, 200, 8, 70);
    // pagoda on the right ridge
    const px = 800, py = 800;
    x.fillRect(px - 26, py - 30, 52, 150);
    for (let k = 0; k < 4; k++) { const w = 120 - k * 20, y = py - k * 62; poly(x, [[px - w, y + 8], [px - w * 0.55, y - 20], [px + w * 0.55, y - 20], [px + w, y + 8], [px + w * 0.5, y + 2], [px - w * 0.5, y + 2]]); }
    x.fillRect(px - 3, py - 290, 6, 50);
  };
  const MID = (x, c) => { x.fillStyle = c; bamboo(x, 52, -20, 1250, 30, 5, 1); bamboo(x, 118, 160, 1250, 22, 9, 1); bamboo(x, 1030, -20, 1250, 30, 7, -1); bamboo(x, 968, 220, 1250, 22, 11, -1); };
  const GROUND = (x, c) => {
    x.fillStyle = c; const pts = [[-PAD, H + 10], [-PAD, 1250]];
    for (let X = -PAD, i = 0; X <= W + PAD + 40; X += 40, i++) pts.push([X, 1222 + 14 * Math.sin(X / 170) - 10 * hs(i, 4)]);
    pts.push([W + PAD + 40, H + 10]); poly(x, pts);
    for (let i = 0; i < 46; i++) { const X = -PAD + i * 33 + hs(i, 2) * 20, hh = 22 + hs(i, 6) * 30; poly(x, [[X, 1234], [X + 5 + hs(i, 1) * 6, 1234 - hh], [X + 13, 1236]]); }
  };
  const NEAR = (x, c) => {
    x.fillStyle = c;
    for (let i = 0; i < 64; i++) { const left = i < 32, X = left ? -PAD + i * 12 + hs(i, 1) * 9 : W + PAD - (i - 32) * 12 - hs(i, 1) * 9, hh = 70 + hs(i, 5) * 150 * (1 - Math.abs((left ? i : i - 32) - 8) / 40), lean = (left ? 1 : -1) * (10 + hs(i, 3) * 44); x.beginPath(); x.moveTo(X - 7, H + 5); x.quadraticCurveTo(X + lean * 0.3, H - hh * 0.55, X + lean, H - hh); x.quadraticCurveTo(X + lean * 0.5 + 6, H - hh * 0.5, X + 8, H + 5); x.fill(); }
    x.fillRect(-PAD, H - 26, W + 2 * PAD, 30);
  };
  const FRAME = (x, c) => { // valance and posts: fixed paper frame
    x.fillStyle = c; x.fillRect(-PAD, -4, W + 2 * PAD, 54);
    for (let X = -PAD, i = 0; X < W + PAD; X += 60, i++) poly(x, [[X, 48], [X + 60, 48], [X + 30, 98 + 10 * hs(i, 8)]]);
    x.fillRect(-PAD, 0, PAD + 20, H); x.fillRect(W - 20, 0, PAD + 20, H);
  };
  let grain = null;
  const mkGrain = () => {
    const c = FK.mk(256, 256), x = c.getContext('2d'), im = x.createImageData(256, 256);
    for (let i = 0; i < 65536; i++) { const v = 118 + Math.floor((hs(i, 13) - 0.5) * 120 + (hs(i >> 3, 31) - 0.5) * 70); im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; }
    x.putImageData(im, 0, 0); return c;
  };
  const sw = (t, k, ph, a) => a * Math.sin(t * k + ph) + 0.4 * a * Math.sin(t * k * 2.3 + ph * 1.7);
  const blit = (g, c, dx, dy) => g.drawImage(c, -PAD + dx, dy);
  const T = {
    sway: t => sw(t, 0.9, 2, 16),
    back(g, t) {
      const fl = 1 + 0.03 * FK.noise(t * 7, 0, 4) + 0.018 * Math.sin(t * 31 + 1), wob = FK.noise(t * 1.3, 0, 9);
      g.fillStyle = '#e8b062'; g.fillRect(0, 0, W, H);
      const cx = W / 2 + 40 * wob, cy = H * 0.5 + 20 * FK.noise(t * 1.1, 0, 3);
      const gr = g.createRadialGradient(cx, cy, 30, cx, cy, 1000);
      gr.addColorStop(0, `rgba(255,246,206,${Math.min(1, fl)})`); gr.addColorStop(0.45, `rgba(252,219,146,${0.97 * fl})`); gr.addColorStop(1, 'rgba(206,138,62,1)');
      g.fillStyle = gr; g.fillRect(0, 0, W, H);
      for (let i = 0; i < 46; i++) { // paper fibre blotches
        const x = hs(i, 3) * W, y = hs(i, 9) * H, r = 60 + hs(i, 5) * 150, b = g.createRadialGradient(x, y, 0, x, y, r);
        b.addColorStop(0, i % 2 ? 'rgba(255,250,215,.12)' : 'rgba(190,120,50,.08)'); b.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = b; g.fillRect(x - r, y - r, 2 * r, 2 * r);
      }
      g.fillStyle = 'rgba(150,80,20,.13)'; for (let x = 90; x < W; x += 180) g.fillRect(x - 2, 0, 4, H);
      blit(g, layer('far', FAR, { tint: 'rgba(118,66,26,.62)', rim: 'rgba(255,236,176,.5)', blur: 8, dx: 6, dy: 8 }), sw(t, 0.8, 0.5, 7), sw(t, 1.3, 1, 2));
      blit(g, layer('mid', MID, { tint: 'rgba(66,34,12,.84)', blur: 11, dx: 8, dy: 11 }), sw(t, 0.75, 1.4, 12), sw(t, 1.1, 3, 3));
      blit(g, layer('ground', GROUND, { tint: '#2a1508', blur: 13, dx: 8, dy: -12, sh: 'rgba(70,28,4,.35)' }), T.sway(t) * 0.7, 0);
    },
    front(g, t) {
      blit(g, layer('near', NEAR, { tint: '#120a05', blur: 14, dx: 10, dy: -10 }), sw(t, 0.7, 4, 26), 0);
      blit(g, layer('frame', FRAME, { tint: '#150b05', blur: 14, dx: 8, dy: 14 }), 0, 0);
      // lit paper lanterns hang from the valance and swing (glow, cut ribs)
      [[150, 150, 38], [330, 128, 30], [540, 136, 34], [750, 128, 30], [930, 150, 38]].forEach(([x, y, r], i) => {
        const a = 0.07 * Math.sin(t * 1.5 + i * 1.3), fl = 0.9 + 0.1 * FK.noise(t * 6 + i, 0, 5);
        g.save(); g.translate(x, 60); g.rotate(a); g.translate(0, y - 60);
        const gl = g.createRadialGradient(0, 0, 4, 0, 0, r * 2.6); gl.addColorStop(0, `rgba(255,200,90,${0.55 * fl})`); gl.addColorStop(1, 'rgba(255,200,90,0)');
        g.fillStyle = gl; g.fillRect(-r * 3, -r * 3, r * 6, r * 6);
        g.fillStyle = '#150b05'; g.fillRect(-1.5, -y + 54 - 0, 3, y - 60 + 4);
        g.fillStyle = `rgba(255,${176 + Math.round(30 * fl)},64,1)`; g.beginPath(); g.ellipse(0, 0, r * 0.82, r, 0, 0, TAU); g.fill();
        g.strokeStyle = '#150b05'; g.lineWidth = 3; for (const k of [-0.5, 0, 0.5]) { g.beginPath(); g.ellipse(0, 0, r * 0.82 * Math.abs(k * 2) + 1, r, 0, 0, TAU); g.stroke(); }
        g.fillStyle = '#150b05'; g.fillRect(-r * 0.4, -r - 5, r * 0.8, 8); g.fillRect(-r * 0.4, r - 3, r * 0.8, 8); g.restore();
      });
      // translucent sheet: grain (shifts each frame), lamp bloom, vignette
      grain = grain || mkGrain();
      const f = Math.floor(t * 24), ox = Math.floor(hs(f, 1) * 256), oy = Math.floor(hs(f, 2) * 256);
      g.save(); g.globalCompositeOperation = 'soft-light'; g.globalAlpha = 0.34; g.fillStyle = g.createPattern(grain, 'repeat');
      g.translate(-ox, -oy); g.fillRect(ox, oy, W, H); g.restore();
      const fl = 1 + 0.03 * FK.noise(t * 7, 0, 4);
      g.save(); g.globalCompositeOperation = 'screen'; const bl = g.createRadialGradient(W / 2, H * 0.5, 0, W / 2, H * 0.5, 620); bl.addColorStop(0, `rgba(255,190,90,${0.16 * fl})`); bl.addColorStop(1, 'rgba(255,190,90,0)'); g.fillStyle = bl; g.fillRect(0, 0, W, H); g.restore();
      FK.vignette(g, 0.3, 0.5, 1000);
    },
  };
  T.shadowPass = (g, fn) => { g.save(); g.filter = 'blur(7px)'; g.globalAlpha = 0.4; g.translate(11, 15); fn('#5b2a06'); g.restore(); };
  window.THEATRE = T;
})();
