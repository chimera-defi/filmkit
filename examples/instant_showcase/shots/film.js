// film.js: "One Idea. A Thousand Worlds." One shot, one hand-painted look (paper, brush blobs, painted shadows). Every frame is a pure function of T
// (FK.hash / FK.noise only, the "boil" is floor(T*8)). The amber light of the robot is the thread: each beat starts with a brush wipe
// that grows out of the chest light (a wet amber-edged disc) and a spark that flies to the new scene's focal circle.
(() => {
  const F = window.FILM, W = 1920, H = 1080, TAU = Math.PI * 2, cl = FK.clamp, lerp = FK.lerp, e3 = FK.ease.out3, io = FK.ease.inOut3, ob = FK.ease.outBack;
  const hh = FK.hash, nz = FK.noise, pr = FK.prog, C = { iv: '#f1ead8', teal: '#1f9d9a', amb: '#f2a33a', ink: '#2a2623', cream: '#fbf6e8' };
  const RX = 470, RY = 960, S = 1.3, B = F.beats, MONO = 'DejaVu Sans Mono, monospace';
  let bt = 0, TT = 0, PAPER = null;
  const idx = T => { let i = 0; B.forEach((b, j) => { if (T >= b.s - 1e-9) i = j; }); return i; };
  const rxAt = T => (T < 44 ? RX : lerp(RX, 600, io(pr(T, 44, 46.5))));            // the robot only walks in the last beat
  const swell = T => Math.max(0, ...B.slice(1).map(b => pr(T, b.s - .35, b.s) * (1 - pr(T, b.s, b.s + .5))));
  const HOPS = [1.2, 3.3, 6.3, 13.4, 20.4, 27.4, 34.3, 36.9, 47.6];
  function hop(T) { let y = 0, sq = 0; for (const h of HOPS) { const u = T - h;
    if (u >= 0 && u < .5) { y = -130 * Math.sin(Math.PI * u / .5); sq = -.1 * Math.sin(Math.PI * u / .5); }
    else if (u >= .5 && u < .95) { const v = (u - .5) / .45; sq = .26 * Math.sin(v * Math.PI) * Math.exp(-v * 1.4); } } return { y, sq }; }
  // ---------- paint kit
  const sm = (g, P) => { const n = P.length; g.moveTo((P[0][0] + P[n - 1][0]) / 2, (P[0][1] + P[n - 1][1]) / 2);
    for (let i = 0; i < n; i++) { const p = P[i], q = P[(i + 1) % n]; g.quadraticCurveTo(p[0], p[1], (p[0] + q[0]) / 2, (p[1] + q[1]) / 2); } g.closePath(); };
  function blob(g, x, y, rx, ry, col, o = {}) { // a wobbly painted shape: fill, painted shadow crescent, highlight, bristles, ink edge
    const n = o.pts || 26, nn = 2 / (o.n || 2), j = o.j ?? .04, sd = o.seed || 0, P = [];
    for (let i = 0; i < n; i++) { const a = i / n * TAU, c = Math.cos(a), s = Math.sin(a), w = 1 + j * (nz(c * 1.7 + sd, s * 1.7 + bt * .5, 5) * 2 + hh(i, sd + bt * 9) - .5);
      P.push([Math.sign(c) * Math.pow(Math.abs(c), nn) * rx * w, Math.sign(s) * Math.pow(Math.abs(s), nn) * ry * w]); }
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.globalAlpha *= o.a ?? 1; g.beginPath(); sm(g, P); g.fillStyle = col; g.fill();
    if (o.shade !== false) { g.save(); g.clip(); g.fillStyle = 'rgba(42,38,35,.17)'; g.fillRect(-rx * 1.3, -ry * 1.3, rx * 2.6, ry * 2.6);
      g.fillStyle = col; g.beginPath(); g.ellipse(-rx * .14, -ry * .16, rx * 1.02, ry * .98, 0, 0, TAU); g.fill();
      g.fillStyle = 'rgba(255,252,238,.28)'; g.beginPath(); g.ellipse(-rx * .33, -ry * .38, rx * .42, ry * .3, -.4, 0, TAU); g.fill();
      g.lineCap = 'round'; for (let k = 0; k < 5; k++) { g.strokeStyle = k % 2 ? 'rgba(255,255,255,.1)' : 'rgba(42,38,35,.07)'; g.lineWidth = 4 + hh(k, sd) * 8;
        const yy = (hh(k, sd + 3) * 2 - 1) * ry * .8; g.beginPath(); g.moveTo(-rx, yy + 14); g.quadraticCurveTo(0, yy - 12, rx, yy + 6); g.stroke(); } g.restore(); }
    if (o.lw !== 0) { g.beginPath(); sm(g, P); g.strokeStyle = 'rgba(42,38,35,.55)'; g.lineWidth = o.lw || 3.5; g.lineJoin = 'round'; g.stroke(); }
    g.restore(); }
  function brush(g, pts, w, col, a = 1, o = {}) { // an open brush stroke with a lighter bristle streak
    const P = pts.map(([x, y], i) => [x + (hh(i, bt + 3) - .5) * (o.j ?? 2), y + (hh(i, bt + 9) - .5) * (o.j ?? 2)]);
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.globalAlpha *= a;
    for (const [dy, ww, c, al] of [[0, w, col, 1], [-w * .22, w * .22, 'rgba(255,255,255,.22)', 1]]) { g.strokeStyle = c; g.lineWidth = ww; g.globalAlpha = (g.globalAlpha) * 1; g.beginPath();
      g.moveTo(P[0][0], P[0][1] + dy); for (let i = 1; i < P.length - 1; i++) g.quadraticCurveTo(P[i][0], P[i][1] + dy, (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2 + dy);
      g.lineTo(P[P.length - 1][0], P[P.length - 1][1] + dy); g.stroke(); }
    g.restore(); }
  const line = (g, x0, y0, x1, y1, w, col, a = 1) => brush(g, [[x0, y0], [(x0 + x1) / 2, (y0 + y1) / 2 + 3], [x1, y1]], w, col, a);
  function txt(g, s, x, y, px, col, o = {}) { const drawPx = Math.max(px, 55); let sx = 1;
    if (drawPx > px) { g.save(); g.font = `${o.w || 900} ${px}px ${o.f || 'Inter, sans-serif'}`; const w0 = g.measureText(s).width;
      g.font = `${o.w || 900} ${drawPx}px ${o.f || 'Inter, sans-serif'}`; const w1 = g.measureText(s).width; g.restore(); if (w1 > 0) sx = w0 / w1; }
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale((o.sc || 1) * sx, o.sc || 1); g.font = `${o.w || 900} ${drawPx}px ${o.f || 'Inter, sans-serif'}`; g.textAlign = o.al || 'left'; g.textBaseline = 'alphabetic';
    if (o.halo) { g.lineJoin = 'round'; g.strokeStyle = o.halo; g.lineWidth = drawPx * .2; g.strokeText(s, 0, 0); }
    g.fillStyle = 'rgba(42,38,35,.16)'; g.fillText(s, 3, 5); g.fillStyle = col; g.fillText(s, 0, 0); g.restore(); }
  function paper() { // ivory paper, mottled washes, fibres, grain, warm edges (built once)
    const c = FK.mk(W, H), g = c.getContext('2d'); g.fillStyle = C.iv; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 70; i++) { const x = hh(i, 1) * W, y = hh(i, 2) * H, r = 150 + hh(i, 3) * 380, gr = g.createRadialGradient(x, y, 0, x, y, r); const w = hh(i, 4) > .5;
      gr.addColorStop(0, w ? 'rgba(255,248,225,.35)' : 'rgba(214,190,140,.13)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    for (let i = 0; i < 2600; i++) { const x = hh(i, 5) * W, y = hh(i, 6) * H, a = hh(i, 7) * TAU, l = 8 + hh(i, 8) * 36; g.strokeStyle = hh(i, 9) > .5 ? 'rgba(150,120,70,.07)' : 'rgba(255,255,255,.22)'; g.lineWidth = 1;
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l / 2, y + Math.sin(a + 1) * l / 2, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
    for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(120,90,50,${.03 + hh(i, 12) * .05})`; g.fillRect(hh(i, 10) * W, hh(i, 11) * H, 1.6, 1.6); }
    const v = g.createRadialGradient(W / 2, H / 2, H * .5, W / 2, H / 2, H * 1.1); v.addColorStop(0, 'rgba(160,110,50,0)'); v.addColorStop(1, 'rgba(160,110,50,.22)'); g.fillStyle = v; g.fillRect(0, 0, W, H); return c; }
  function wash(g, col, a, cx = W * .62, cy = H * .5, r = 1000) { const gr = g.createRadialGradient(cx, cy, 0, cx, cy, r); gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.save(); g.globalAlpha = a; g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore(); }
  function floor(g, col) { blob(g, 960, 1050, 1150, 120, col, { a: .55, shade: false, lw: 0, j: .03 }); for (let i = 0; i < 9; i++) line(g, 100 + i * 220 + hh(i, 1) * 60, 960 + hh(i, 2) * 60, 280 + i * 220, 975 + hh(i, 3) * 60, 10, col, .35); }
  function glow(g, x, y, r, col, a) { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(242,163,58,0)'); g.save(); g.globalAlpha = a; g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore(); }
  function disc(g, x, y, r, col = C.amb) { if (r < 2) return; glow(g, x, y, r * 2.6, 'rgba(242,163,58,.7)', .6); blob(g, x, y, r, r, col, { j: .03, lw: 3 }); blob(g, x - r * .3, y - r * .3, r * .22, r * .16, '#fff3c8', { shade: false, lw: 0, a: .75 }); }
  // ---------- the robot (feet at x, RY; units are robot px, scaled by S)
  function robot(g, T, o = {}) {
    const x = o.x ?? rxAt(T), { y, sq } = hop(T), bob = Math.sin(T * 3.2) * 5, sw = swell(T), lit = o.lit ?? 1;
    const look = o.look || [Math.sin(T * .9) * .6, Math.sin(T * .6 + 1) * .3], p = (T + .35) % 3.1, bl = p < .14 ? Math.abs(p - .07) / .07 : 1;
    blob(g, x, RY + 6, 120 * (1 + y / 500), 20, 'rgba(42,38,35,.22)', { shade: false, lw: 0 });
    g.save(); g.translate(x, RY + y); g.scale(S * (1 + sq * .9), S * (1 - sq));
    blob(g, -50, -10, 40, 17, '#d9cfb4'); blob(g, 50, -10, 40, 17, '#d9cfb4');
    const arm = (sg, h) => { const sx = sg * 92, sy = -200 + bob, hx = h ? h[0] : sg * 126, hy = h ? h[1] : -105 + Math.sin(T * 2.4 + sg) * 8;
      brush(g, [[sx, sy], [(sx + hx) / 2 + sg * 14, (sy + hy) / 2], [hx, hy]], 34, C.ink, .8, { j: 0 }); brush(g, [[sx, sy], [(sx + hx) / 2 + sg * 14, (sy + hy) / 2], [hx, hy]], 25, C.cream, 1, { j: 0 }); blob(g, hx, hy, 19, 18, C.cream); };
    arm(-1, o.armL); blob(g, 0, -150 + bob * .5, 90, 100, C.cream, { n: 3.2 }); line(g, -72, -105 + bob * .5, 72, -108 + bob * .5, 20, C.teal, .85); line(g, -60, -190, -22, -200, 9, C.teal, .6); arm(1, o.armR);
    blob(g, -112, -300 + bob, 17, 28, C.teal); blob(g, 112, -300 + bob, 17, 28, C.teal); blob(g, 0, -300 + bob, 114, 86, C.cream, { n: 3 }); blob(g, 0, -296 + bob, 88, 56, '#e7dcbd', { n: 3, shade: false, lw: 2 });
    line(g, 0, -384 + bob, 0, -418 + bob, 6, C.ink, .85); blob(g, 0, -430 + bob, 12, 12, C.amb, { shade: false, lw: 2.5 });
    for (const sg of [-1, 1]) { const ex = sg * 40 + look[0] * 7, ey = -298 + bob + look[1] * 5; blob(g, ex, ey, 26, 26 * Math.max(.08, bl), C.teal, { shade: false, lw: 2.5 });
      if (bl > .4) { blob(g, ex + look[0] * 6, ey + look[1] * 5, 11, 11, C.ink, { shade: false, lw: 0 }); blob(g, ex - 7, ey - 8, 6, 6, '#fff', { shade: false, lw: 0 }); } }
    const r = 25 * (1 + 1.5 * sw), cy = -150 + bob * .5; glow(g, 0, cy, r * 4.5, 'rgba(242,163,58,.75)', (.55 + .35 * sw) * lit); blob(g, 0, cy, r + 7, r + 7, '#3b8f8c', { shade: false, lw: 2 });
    blob(g, 0, cy, r, r, lit > .9 ? C.amb : '#c98a3a', { shade: false, lw: 0 }); glow(g, 0, cy, r * 1.1, 'rgba(255,240,190,.9)', lit); g.restore(); }
  const chest = T => [rxAt(T), RY - 150 * S];
  // ---------- captions (whole, ~100 px, 2 lines max, high above the bottom)
  function cap(g, i, t, pos) { const b = B[i], cs = b.caps; let k = -1; cs.forEach((c, j) => { if (t >= c[0] - 1e-9) k = j; }); if (k < 0) return;
    const u = t - cs[k][0], first = i === 0 && k === 0, a = first ? 1 : pr(u, 0, .25), pre = k > 0 ? 1 - pr(u, 0, .15) : 0, lines = cs[k][1].split('|'), px = 100, [x, y0] = pos || [90, 150];
    g.save(); lines.forEach((s, j) => { const y = y0 + j * 108 + (1 - e3(first ? 1 : a)) * 24; g.globalAlpha = a; g.font = `900 ${px}px Inter, sans-serif`; const w = g.measureText(s).width;
      line(g, x - 8, y + 20, x + w + 8, y + 22, 26, b.accent, .45 * a); txt(g, s, x, y, px, C.ink, { halo: 'rgba(251,246,232,.95)' }); });
    if (pre > 0) { g.globalAlpha = pre; } g.restore(); }
  function orb(g, t, to, t0 = .5, dur = .9) { const u = pr(t, t0, t0 + dur); if (u <= 0 || u >= 1) return; const c = chest(TT), p = io(u);
    disc(g, lerp(c[0], to[0], p), lerp(c[1], to[1], p) - Math.sin(Math.PI * p) * 160, 24 - 8 * p); }
  const sparks = (g, x, y, t, n = 12, R = 140, col = C.amb) => { for (let k = 0; k < n; k++) { const a = hh(k, 4) * TAU, d = e3(cl(t)) * R * (.5 + hh(k, 5)); blob(g, x + Math.cos(a) * d, y + Math.sin(a) * d, 7 * (1 - t), 7 * (1 - t), col, { shade: false, lw: 0, a: 1 - t }); } };
  const base = (g, col, a = .22) => { g.drawImage(PAPER, 0, 0); wash(g, col, a * 1.5); wash(g, col, a * .9, W * .1, H * .9, 700); };
  // ---------- beat 0: Instant
  function s0(g, t) { base(g, C.amb, .3); floor(g, '#d9c9a0'); const T = t;
    glow(g, 1290, 330, 560, 'rgba(242,163,58,.5)', .5 + .1 * Math.sin(T * 2));
    line(g, 870, 410, 870 + 840 * e3(pr(t, 0, .7)) + 20, 415, 30, C.amb, .6); txt(g, 'One Idea.', 1290 + Math.sin(T * 1.7) * 6, 380 + Math.sin(T * 2.3) * 4, 250, C.ink, { al: 'center', rot: -.02 + Math.sin(T * 1.3) * .006, halo: 'rgba(251,246,232,.9)' });
    if (t > 2.3) { const u = ob(pr(t, 2.3, 2.9)); txt(g, 'A Thousand Worlds.', 1260, 540, 100, C.teal, { al: 'center', sc: u, rot: .01, halo: 'rgba(251,246,232,.9)' }); }
    for (let k = 0; k < 8; k++) { const u = ob(pr(t, .12 + .14 * k, .5 + .14 * k)); if (u <= 0) continue; const x = 930 + k * 128, y = 640 + Math.sin(T * 2 + k) * 12; disc(g, x, y, 42 * u, B[k].accent); }
    robot(g, T, { armR: [150 + Math.sin(T * 3) * 10, -250 + Math.sin(T * 4) * 20], look: [.8, -.1] });
    for (let k = 0; k < 10; k++) { const ph = (T * .7 + hh(k, 1)) % 1, c = chest(T); blob(g, c[0] + (hh(k, 2) - .5) * 160 * ph, c[1] - ph * 300, 8 * (1 - ph), 8 * (1 - ph), C.amb, { shade: false, lw: 0, a: 1 - ph }); }
    cap(g, 0, t, [860, 790]); }
  // ---------- beat 1: research
  function s1(g, t) { base(g, B[1].accent, .2); floor(g, '#d8c3a0'); const T = TT;
    const tx = [-270, -120, 20, 150, 290, 0], ty = [70, -10, 40, -20, 60, 20], tr = [-.2, -.1, .04, .12, .2, .02];
    for (let k = 0; k < 6; k++) { const u = e3(pr(t, .4 + .45 * k, 1.5 + .45 * k)), main = k === 5, w = main ? 560 : 400, h = main ? 640 : 520, px = 1290 + tx[k], py = 640 + ty[k];
      const x = lerp(2400, px, u), y = lerp(150 + 80 * k, py, u) + Math.sin(t * 2 + k) * 4 * u, r = lerp(.9, tr[k], u) + Math.sin(t * 1.5 + k) * .01;
      g.save(); g.translate(x, y); g.rotate(r); blob(g, 8, 10, w / 2, h / 2, 'rgba(42,38,35,.2)', { n: 3.4, shade: false, lw: 0 }); blob(g, 0, 0, w / 2, h / 2, main ? C.cream : '#f7efd8', { n: 3.4, j: .012 });
      for (let l = 0; l < 9; l++) { const ly = -h / 2 + 70 + l * (h - 130) / 8, ln = (.55 + .4 * hh(l, k + 2)) * (w - 100); if (main && l === 5) { line(g, -w / 2 + 50, ly, -w / 2 + 50 + (w - 100) * e3(pr(t, 5, 6.2)) * .9, ly, 34, C.amb, .7); }
        line(g, -w / 2 + 50, ly, -w / 2 + 50 + ln, ly + 2, 8, C.ink, .45); }
      const note = pr(t, 2.2 + .3 * k, 3 + .3 * k); if (note > 0) { const my = -h / 2 + 100 + hh(k, 7) * h * .4; brush(g, [[w / 2 - 38, my], [w / 2 - 20, my - 14 * Math.sin(note * 6)], [w / 2 - 38 + 22 * note, my + 24 * note]], 7, B[1].accent, .85); } g.restore(); }
    const pts = [[900, 400, 1.4], [1150, 470, 2.4], [1500, 560, 3.2], [1250, 760, 4.0], [1300, 725, 4.8], [1330, 722, 7]], m = (() => { let i = 0; while (i < pts.length - 2 && t >= pts[i + 1][2]) i++; const a = pts[i], b = pts[i + 1], u = io(cl((t - a[2]) / (b[2] - a[2]))); return [lerp(a[0], b[0], u), lerp(a[1], b[1], u)]; })();
    if (t > 1.4) { const k = 1 + .12 * Math.sin(t * 5) * pr(t, 4.6, 7); line(g, m[0] + 70, m[1] + 70, m[0] + 150, m[1] + 170, 22, C.teal, .95); blob(g, m[0], m[1], 96 * k, 96 * k, 'rgba(255,255,255,.35)', { shade: false, lw: 0 }); blob(g, m[0], m[1], 96 * k, 96 * k, 'rgba(0,0,0,0)', { shade: false, lw: 15 });
      blob(g, m[0], m[1], 96 * k, 96 * k, 'rgba(242,163,58,0)', { shade: false, lw: 0 }); g.save(); g.strokeStyle = C.amb; g.lineWidth = 15; g.beginPath(); g.arc(m[0], m[1], 96 * k, 0, TAU); g.stroke(); g.restore(); glow(g, m[0] - 30, m[1] - 35, 40, '#fff', .5); }
    else orb(g, t, [900, 400], .5, .9);
    if (t > 5.2 && t < 6.6) sparks(g, 1330, 722, (t - 5.2) / 1.4, 10, 90);
    robot(g, T, { look: [cl((m[0] - RX) / 700, -1, 1), cl((m[1] - 650) / 300, -1, 1)], armR: [150, -230 + Math.sin(T * 3) * 15] }); cap(g, 1, t); }
  // ---------- beat 2: Atlas / Sterling
  function s2(g, t) { base(g, B[2].accent, .2); floor(g, '#cfc4a8'); const T = TT, pu = ob(pr(t, .5, 1.4));
    line(g, 960, 300, 985, 405, 5, C.ink, .6); line(g, 1160, 300, 1135, 405, 5, C.ink, .6); const sway = Math.sin(t * 1.4) * .02; g.save(); g.translate(1060, 450); g.rotate(sway); blob(g, 0, 0, 160, 52, C.cream, { n: 3.4 }); txt(g, 'Atlas', 0, 28, 80, C.ink, { al: 'center' }); g.restore();
    g.save(); g.translate(1060, 790); g.scale(pu, pu); line(g, -250, 60, -270, 150, 28, '#8e6a44', 1); line(g, 250, 60, 270, 150, 28, '#8e6a44', 1); blob(g, 0, 0, 340, 74, '#b98a5e', { n: 3 });
    g.translate(0, -90); g.rotate(-.04); blob(g, 0, 0, 270, 150, '#f6e6bd', { n: 3.4, j: .015 }); blob(g, -120, -20, 70, 48, '#8fb36b', { shade: false, lw: 2 }); blob(g, 20, 20, 90, 54, '#8fb36b', { shade: false, lw: 2, seed: 4 }); blob(g, 150, -30, 60, 40, '#9ccfc7', { shade: false, lw: 2, seed: 8 });
    g.setLineDash([16, 14]); g.lineDashOffset = -t * 30; g.strokeStyle = B[2].accent; g.lineWidth = 6; g.beginPath(); g.moveTo(-190, 60); g.quadraticCurveTo(-60, -90, 40, -10); g.quadraticCurveTo(120, 60, 190, -50); g.stroke(); g.setLineDash([]);
    const fl = Math.sin(t * 4) * 4; g.fillStyle = C.amb; g.beginPath(); g.moveTo(190, -50); g.lineTo(190, -120 + fl); g.lineTo(235, -105 + fl); g.lineTo(190, -90 + fl); g.fill(); g.restore();
    const cu = ob(pr(t, 1, 1.8)); g.save(); g.translate(1560, 640); g.scale(cu, cu); blob(g, 0, 0, 280, 270, C.cream, { n: 3.4 }); blob(g, 0, -210, 230, 38, B[2].accent, { n: 3.4, shade: false, lw: 2.5 }); txt(g, 'Sterling', 0, -192, 52, C.cream, { al: 'center', sc: 1 });
    for (let k = 0; k < 6; k++) { const hgt = (90 + 100 * (.5 + .5 * nz(k * 1.3, 2, 2))) * e3(pr(t, 1.6 + .18 * k, 2.8)) * (1 + .05 * Math.sin(t * 1.8 + k)); blob(g, -190 + k * 76, 150 - hgt / 2, 28, hgt / 2, [B[2].accent, C.teal, '#8fb36b'][k % 3], { n: 3.2, j: .02 }); }
    const n = Math.floor(40 * pr(t, 3, 4.8)); if (n > 1) brush(g, [...Array(n)].map((_, i) => [-215 + i * 11, 20 - i * 3 - 38 * Math.sin(i * .22) - 20 * nz(i * .15, 1, 3)]), 9, C.teal, .95, { j: 0 }); g.restore();
    const kc = ob(pr(t, 1.6, 2.3)); if (t > 1.5) { g.save(); g.translate(1790, 430); g.scale(kc, kc); blob(g, 0, 0, 82, 82, C.cream, { lw: 4 }); for (let q = 0; q < 4; q++) { g.save(); g.rotate(q * Math.PI / 2); blob(g, 0, -46, 13, 42, q % 2 ? C.teal : B[2].accent, { shade: false, lw: 2 }); g.restore(); }
      g.save(); g.rotate(Math.sin(t * .8) * .5 + nz(t * .5, 1, 4) * .2); line(g, 0, 8, 0, -62, 7, C.ink, .9); g.restore(); disc(g, 0, 0, 14); g.restore(); } else orb(g, t, [1790, 430], .5, .9);
    robot(g, T, { look: [.8, -.1], armR: [150, -200 + Math.sin(T * 3) * 12] }); cap(g, 2, t); }
  // ---------- beat 3: crypto
  function coin(g, x, y, t, flat) { const sx = flat ? 1 : Math.max(.15, Math.abs(Math.cos(t * 9))); if (flat) { blob(g, x, y + 11, 54, 17, '#c78a2b', { shade: false, lw: 2 }); blob(g, x, y, 54, 17, C.amb, { shade: false, lw: 2 }); blob(g, x, y - 1, 34, 9, '#f8c870', { shade: false, lw: 0 }); }
    else { blob(g, x, y, 48 * sx, 48, C.amb, { lw: 3 }); blob(g, x, y, 30 * sx, 30, '#f8c870', { shade: false, lw: 0 }); } }
  function s3(g, t) { base(g, B[3].accent, .2); floor(g, '#d2c3b5'); const T = TT, xs = [820, 1060, 1300, 1540, 1780], slot = 3, drop = io(pr(t, 4.2, 4.9)), land = pr(t, 4.9, 5.4);
    for (let k = 0; k < 4; k++) if (t > .9 + .35 * k) { const lx = (xs[k] + xs[k + 1]) / 2; if (k + 1 === slot && land === 0) continue; blob(g, lx, 600, 36, 17, '#9b8aa8', { n: 2.4, lw: 3 }); blob(g, lx, 600, 20, 7, C.iv, { shade: false, lw: 0 }); }
    xs.forEach((x, k) => { if (k === slot) return; const u = ob(pr(t, .9 + .35 * k, 1.5 + .35 * k)); if (u <= 0) return; const lit = pr(t, 5 + Math.abs(k - slot) * .25, 5.4 + Math.abs(k - slot) * .25);
      g.save(); g.translate(x, 600); g.scale(u, u); blob(g, 0, 0, 86, 76, lit > 0 ? '#c8aee6' : '#a88bd0', { n: 3.2 }); blob(g, 0, 0, 52, 44, C.cream, { n: 3, shade: false, lw: 2 });
      if (k % 2 === 0) { blob(g, 0, 0, 24, 24, C.amb, { shade: false, lw: 2.5 }); } else { blob(g, 0, 8, 20, 17, C.teal, { n: 3.4, shade: false, lw: 2.5 }); g.strokeStyle = C.ink; g.lineWidth = 6; g.beginPath(); g.arc(0, -4, 13, Math.PI, 0); g.stroke(); }
      if (lit > 0 && lit < 1) glow(g, 0, 0, 160, 'rgba(242,163,58,.8)', .7 * Math.sin(lit * Math.PI)); g.restore(); });
    const hy = lerp(330 + Math.sin(t * 2.5) * 14, 600, drop), sqz = land > 0 ? .22 * Math.sin(land * Math.PI) * Math.exp(-land * 2) : 0;
    if (t > 1.8) { g.save(); g.translate(1540, hy); g.scale(1 + sqz, 1 - sqz); glow(g, 0, 0, 230, 'rgba(242,163,58,.8)', .8); blob(g, 0, 0, 86, 76, C.amb, { n: 3.2 }); blob(g, 0, 0, 50, 42, '#fff0c6', { n: 3, shade: false, lw: 2 }); g.restore(); }
    else orb(g, t, [1540, 330], .5, .9);
    if (land > 0 && land < 1) sparks(g, 1540, 600, land, 14, 170);
    const lk = pr(t, 5.4, 6), lo = lk > 0 ? 0 : Math.max(0, Math.sin(t * 3)) * 16; g.save(); g.translate(1730, 330); g.rotate(Math.sin(t * 2) * .05); g.strokeStyle = C.ink; g.lineWidth = 16; g.beginPath(); g.arc(0, -34 - (lk > 0 ? 0 : 20 + lo), 36, Math.PI, 0); g.lineTo(36, -18); g.stroke();
    blob(g, 0, 0, 62, 52, C.teal, { n: 3.2 }); blob(g, 0, 5, 9, 13, C.ink, { shade: false, lw: 0 }); g.restore();
    for (let s = 0; s < 2; s++) { const x0 = [1000, 1250][s]; for (let k = 0; k < 7; k++) { const t0 = 1.2 + s * 1.6 + .3 * k, u = t - t0, ly = 880 - 15 * k; if (u < 0) continue; const fy = lerp(220, ly, e3(cl(u / .7))); if (u < .7) coin(g, x0, fy, u, false); else coin(g, x0, ly + 5 * Math.exp(-(u - .7) * 8) * Math.sin(u * 30), 0, true); } }
    robot(g, T, { look: [.9, -.3], armR: t > 3 ? [175 * (1 - drop * .3), -320 + 60 * drop] : null }); cap(g, 3, t); }
  // ---------- beat 4: Agent Host / SHA miner
  const hexs = (seed, n) => [...Array(n)].map((_, i) => '0123456789abcdef'[Math.floor(hh(i, seed) * 16)]).join('');
  function s4(g, t) { base(g, B[4].accent, .2); floor(g, '#cbc7a8'); const T = TT; blob(g, 1290, 540, 475, 260, '#a89a7c', { n: 3.4, j: .015 });
    for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { const x = 990 + c * 300, y = 430 + r * 220, k = r * 3 + c, u = ob(pr(t, .5 + .15 * k, 1.1 + .15 * k)); if (u <= 0) continue;
      g.save(); g.translate(x, y); g.scale(u, u); blob(g, 0, 0, 135, 85, '#ddd2b4', { n: 3.4 }); blob(g, -30, -4, 84, 52, '#26423a', { n: 3.4, shade: false, lw: 2 });
      g.save(); g.beginPath(); g.rect(-110, -52, 160, 96); g.clip(); g.font = `600 20px ${MONO}`; g.fillStyle = '#a8e8c0'; const sc = t * 2.4, m0 = Math.floor(sc);
      for (let q = -1; q < 5; q++) { const hs = hexs(7 * (m0 - q) + k * 131 + 3, 13); g.save(); g.font = `600 20px ${MONO}`; const w0 = g.measureText(hs).width;
        g.font = `600 55px ${MONO}`; const w1 = g.measureText(hs).width; g.translate(-108, -34 + (q + (sc - m0)) * 60 + 20); g.scale(w0 / w1, 1); g.fillText(hs, 0, 0); g.restore(); } g.restore();
      for (let q = 0; q < 3; q++) blob(g, 78, -28 + q * 28, 11, 11, hh(q + k * 3, Math.floor(t * 3)) > .5 ? C.amb : '#7fd18f', { shade: false, lw: 2 }); g.restore(); }
    const lock = pr(t, 4.9, 5.3), nonce = Math.floor(400 + 8800 * Math.pow(cl(t / 4.8), 1.6)), bu = ob(pr(t, .3, 1));
    g.save(); g.translate(960, 880); g.scale(bu, bu); g.translate(-960, -880);
    blob(g, 950, 880, 230, 62, C.cream, { n: 3.4 }); txt(g, 'nonce ' + String(nonce).padStart(6, '0'), 950, 898, 46, C.ink, { al: 'center', f: MONO, w: 700 });
    blob(g, 1500, 880, 330, 62, lock > 0 ? '#ffe4a8' : C.cream, { n: 3.4 }); if (lock > 0) glow(g, 1500, 880, 460, 'rgba(242,163,58,.8)', .6 + .3 * Math.sin(t * 7));
    txt(g, lock > 0 ? '0000a3f9c17e5d28' : hexs(Math.floor(t * 14) * 3 + 1, 16), 1500, 897, 46, lock > 0 ? '#a45d00' : C.ink, { al: 'center', f: MONO, w: 700 }); g.restore();
    if (lock > 0 && lock < 1 || (t > 4.9 && t < 6.2)) sparks(g, 1500, 880, cl((t - 4.9) / 1.2), 16, 200);
    if (t < 1.4) orb(g, t, [1200, 880], .4, .8);
    robot(g, T, { look: [.7, .3], armR: [165, -180 + Math.sin(T * 3) * 14] }); cap(g, 4, t); }
  // ---------- beat 5: meadow
  function s5(g, t) { const T = TT, sky = g.createLinearGradient(0, 0, 0, 760); sky.addColorStop(0, '#b4dcef'); sky.addColorStop(1, '#fbf0d6'); g.drawImage(PAPER, 0, 0); g.save(); g.globalAlpha = .88; g.fillStyle = sky; g.fillRect(0, 0, W, 780); g.restore();
    glow(g, 1560, 290, 520, 'rgba(255,214,120,.9)', .8); for (let k = 0; k < 12; k++) { g.save(); g.translate(1560, 290); g.rotate(k / 12 * TAU + t * .12); line(g, 80, 0, 150 + 30 * Math.sin(t * 2 + k), 0, 12, '#ffd070', .5); g.restore(); } disc(g, 1560, 290, 82);
    [[200, 190, 1], [900, 120, .8], [1500, 420, .7], [-100, 520, .9]].forEach(([cx0, cy, s], c) => { const cx = ((cx0 + t * (14 + c * 4) + 400) % (W + 800)) - 400; for (let k = 0; k < 6; k++) blob(g, cx + (k - 2.5) * 95 * s, cy + (k % 2 ? -26 : 14) * s + Math.sin(k) * 10, (120 - Math.abs(k - 2.5) * 12) * s, 70 * s, k % 2 ? '#fffaf0' : '#f2f1ec', { j: .06, seed: c * 9 + k, lw: 2 }); });
    for (const [y, col, amp, sd] of [[690, '#a5cf9a', 60, 1], [790, '#86bd6e', 70, 2], [900, '#6aa857', 50, 3]]) { const pts = [[-100, 1100]]; for (let x = -100; x <= 2100; x += 100) pts.push([x, y + amp * nz(x * .003 + sd * 7, sd, 6) - t * 0 + Math.sin(x * .004 + sd) * 20]); pts.push([2100, 1100]);
      g.save(); g.fillStyle = col; g.strokeStyle = 'rgba(42,38,35,.35)'; g.lineWidth = 3; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); pts.slice(1).forEach(p => g.lineTo(p[0], p[1])); g.closePath(); g.fill(); g.restore(); line(g, 0, y + 24, 1920, y + 12, 18, 'rgba(255,255,255,.15)'); }
    for (let k = 0; k < 40; k++) blob(g, hh(k, 1) * W, 800 + hh(k, 2) * 160, 7, 7, ['#fffaf0', C.amb, '#f4a6b0'][k % 3], { shade: false, lw: 0 });
    for (let k = 0; k < 16; k++) { const x = ((hh(k, 3) * W + t * 70) % (W + 100)) - 50, y = 300 + hh(k, 4) * 400 + Math.sin(t * 2 + k) * 30; blob(g, x, y, 5, 5, 'rgba(255,255,255,.9)', { shade: false, lw: 0 }); }
    const sp = [rxAt(T) + 250 + Math.sin(t * 1.3) * 80, 740 + Math.cos(t * 1.7) * 55];
    robot(g, T, { look: [cl((sp[0] - RX) / 300, -1, 1), cl((sp[1] - 650) / 200, -1, 1)], armR: [(sp[0] - RX) / S * .7, (sp[1] - RY) / S * .75] });
    for (let k = 0; k < 8; k++) { const a = t - k * .06, px = rxAt(T) + 250 + Math.sin(a * 1.3) * 80, py = 740 + Math.cos(a * 1.7) * 55 + k * 4; blob(g, px - k * 6, py, 12 - k, 12 - k, '#f7a84a', { shade: false, lw: 0, a: .6 - k * .07 }); }
    glow(g, sp[0], sp[1], 170, 'rgba(255,140,50,.8)', .7); blob(g, sp[0], sp[1] - 52, 18, 30, '#ffb44a', { shade: false, lw: 2 }); blob(g, sp[0], sp[1], 52, 48, '#f08a3c', { lw: 3 });
    for (const sg of [-1, 1]) { blob(g, sp[0] + sg * 18, sp[1] - 6, 8, 9, C.ink, { shade: false, lw: 0 }); blob(g, sp[0] + sg * 34, sp[1] + 12, 9, 6, '#f7a0a0', { shade: false, lw: 0, a: .8 }); }
    const w0 = (x, T) => Math.sin(T * 1.7 + x * .006) * .7 + Math.sin(T * 3.1 + x * .013) * .3;
    for (let k = 0; k < 170; k++) { const x = hh(k, 1) * 2000 - 40, h = 50 + hh(k, 2) * 70, sw = w0(x, T - t * 0) * h * .35 * (1 + .6 * Math.max(0, Math.sin(T * .9 - x * .0035))); brush(g, [[x, 1085], [x + sw * .4, 1085 - h * .5], [x + sw, 1085 - h]], 7, ['#4f9140', '#68a84a', '#3f8236'][k % 3], .95, { j: 0 }); }
    if (t < 1.5) orb(g, t, [1560, 290], .4, .9); cap(g, 5, t); }
  // ---------- beat 6: Chimera
  function s6(g, t) { base(g, B[6].accent, .22); floor(g, '#d8bfa8'); const T = TT, Cx = 1290, Cy = 700, lit = pr(t, 6.6, 7.4), wake = pr(t, 3.2, 4), bounce = 1 + .03 * Math.sin(t * 5) * lit, rob = rxAt(T);
    const part = (k, fn) => { const a = ob(pr(t, .6 + .2 * k, 1.9 + .2 * k)), ang = hh(k, 3) * TAU, d = 900 * (1 - a); if (a <= 0) return; g.save(); g.translate(Math.cos(ang) * d, Math.sin(ang) * d); g.rotate((1 - a) * 3 * (hh(k, 4) - .5)); g.globalAlpha = Math.min(1, a * 3); fn(); g.restore(); };
    const eye = (x, y, r) => { blob(g, x, y, r, r * (.15 + .85 * wake), lit > .5 ? C.amb : '#2a2623', { shade: false, lw: 2 }); if (lit > .5) glow(g, x, y, r * 4, 'rgba(255,200,80,.9)', lit); };
    if (t < 1.5) disc(g, Cx, Cy - 10, 20 + 10 * Math.sin(t * 8));
    g.save(); g.translate(Cx, Cy + Math.sin(t * 3)); g.scale(1.1 * bounce, 1.1 * (2 - bounce));
    part(0, () => { for (let i = 0; i < 9; i++) { const x = 200 + i * 31, y = 20 - 150 * Math.sin(i * .33) + Math.sin(t * 3 - i * .6) * 14 * (1 + lit); g.save(); g.translate(x, y); g.rotate(i * .3); blob(g, 0, 0, 30 - i * 1.4, 30 - i * 1.4, i % 2 ? '#8ccfc4' : '#cdbbf0', { n: 3.2, lw: 2.5 }); g.restore(); }
      const hx = 200 + 9 * 31, hy = 20 - 150 * Math.sin(9 * .33) + Math.sin(t * 3 - 5.4) * 14 * (1 + lit); blob(g, hx, hy, 34, 22, '#6fc1a8', { rot: .4 }); eye(hx + 8, hy - 6, 6); line(g, hx + 28, hy + 4, hx + 60 + Math.sin(t * 14) * 6, hy + 10, 4, '#b33a3a', 1); });
    part(1, () => { blob(g, 0, 0, 240, 140, '#c9654a', { n: 2.4 }); for (let i = 0; i < 12; i++) coin(g, -150 + i * 28, 70 + 14 * Math.sin(i * .5), 0, true); blob(g, 100, -20, 80, 50, '#f6e6bd', { n: 3.2, rot: .2, lw: 2.5 }); line(g, 60, -10, 140, -30, 5, B[2].accent, .8);
      for (let i = 0; i < 9; i++) brush(g, [[-170 + i * 42, -120], [-170 + i * 42 + Math.sin(t * 2 + i) * 6, -148], [-170 + i * 42 + Math.sin(t * 2 + i) * 12, -172 - hh(i, 2) * 20]], 8, '#4f9140', 1, { j: 0 }); });
    part(2, () => { for (const [x, y] of [[-150, 120], [-60, 130], [90, 125], [180, 115]]) blob(g, x, y, 34, 56, '#a8503a', { n: 2.6 }); });
    part(3, () => { g.save(); g.translate(-210, -110 + Math.sin(t * 2) * 5); g.rotate(-.1 * lit); for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; g.save(); g.rotate(a); g.translate(0, -118); blob(g, 0, 0, 34, 42, i % 2 ? '#f6e6bd' : '#9ccfc7', { n: 3, lw: 2.5, rot: .2 }); line(g, -10, -8, 10, 10, 4, B[2].accent, .8); g.restore(); }
      blob(g, 0, 0, 96, 92, '#e8b25c', { lw: 3.5 }); blob(g, -62, -60, 22, 22, '#e8b25c'); blob(g, 62, -60, 22, 22, '#e8b25c'); eye(-34, -14, 15); eye(34, -14, 15); blob(g, 0, 22, 18, 12, '#b6453f', { shade: false, lw: 2 }); line(g, -30, 50, 0, 62 + 8 * lit, 5, C.ink, .8); line(g, 0, 62 + 8 * lit, 30, 50, 5, C.ink, .8); g.restore(); });
    part(4, () => { g.save(); g.translate(70, -215 + Math.sin(t * 2.2 + 1) * 5); line(g, 0, 90, -20, 190, 40, '#e8dcc0', 1); blob(g, 0, 0, 74, 60, '#efe6d2', { n: 2.6, lw: 3.5 });
      for (const sg of [-1, 1]) { brush(g, [[sg * 40, -50], [sg * 80, -100 - 10 * Math.sin(t * 2 + sg)], [sg * 110, -80], [sg * 96, -55]], 12, '#4f9140', 1, { j: 0 }); eye(sg * 28, -6, 10); }
      for (let i = 0; i < 5; i++) brush(g, [[-20 + i * 10, 50], [-24 + i * 11, 80 + 10 * Math.sin(t * 3 + i)], [-20 + i * 10, 104]], 7, '#9ccfc7', 1, { j: 0 }); g.restore(); });
    part(0, () => { for (let i = 0; i < 5; i++) { const x = 200 + i * 31, y = 20 - 150 * Math.sin(i * .33) + Math.sin(t * 3 - i * .6) * 14 * (1 + lit); g.save(); g.translate(x, y); g.rotate(i * .3); g.rotate(-i * .3); txt(g, ['a3', 'f9', 'c1', '7e', '5d'][i], 0, 7, 20, C.ink, { al: 'center', f: MONO, w: 700 }); g.restore(); } });
    glow(g, -60, 20, 150, 'rgba(255,180,60,.9)', lit * .85); blob(g, -60, 20, 38, 38, '#fff0c6', { shade: false, lw: 3, a: lit });
    g.restore(); const ru = pr(t, 4, 6.5, 'inOut3');
    if (t < 4 || t > 6.4) robot(g, T, { lit: t > 6.4 ? lerp(1, .4, pr(t, 6.4, 7.2)) : 1, look: [.9, -.1], armR: t > 5.6 ? [170, -190 + Math.sin(T * 3) * 6] : null, x: rob }); else robot(g, T, { lit: 1, look: [.9, -.1], armR: [170, -190], x: rob });
    if (t > 6.2 && t < 7.4) { const u = io(pr(t, 6.2, 7.2)), c = chest(T); disc(g, lerp(c[0], Cx - 66, u), lerp(c[1], Cy + 22, u) - Math.sin(u * Math.PI) * 130, 22); }
    if (t > 7.1 && t < 8.4) sparks(g, Cx - 66, Cy + 22, (t - 7.1) / 1.3, 20, 320); cap(g, 6, t); }
  // ---------- beat 7: credits plate (the standard end card draws over it)
  function s7(g, t) { g.drawImage(PAPER, 0, 0); wash(g, C.amb, .5, 960, 540, 900); disc(g, 960 + Math.sin(t * 2) * 10, 540, 90); }
  const SC = [s0, s1, s2, s3, s4, s5, s6, s7];
  function wipe(g, k, T) { // wet amber-edged brush disc grown from the chest light; scene k shows inside it
    const w = T - B[k].s, c = chest(T), R = lerp(34, 1800, io(w / .9)), P = [];
    for (let i = 0; i < 40; i++) { const a = i / 40 * TAU, r = R * (1 + .07 * nz(Math.cos(a) * 2.2 + 3, Math.sin(a) * 2.2 + w * 2, 8) + (hh(i, 5 + Math.floor(w * 12)) - .5) * .05); P.push([c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r]); }
    g.save(); g.beginPath(); sm(g, P); g.save(); g.clip(); SC[k](g, w); g.restore();
    g.beginPath(); sm(g, P);
    const a = 1 - pr(w, .55, .9); g.lineJoin = 'round'; g.strokeStyle = C.amb; g.lineWidth = 46 * (1 - .5 * w / .9); g.globalAlpha = .85 * a; g.stroke(); g.strokeStyle = '#fff3c8'; g.lineWidth = 9; g.globalAlpha = .6 * a; g.stroke();
    g.globalAlpha = a * .55; g.lineCap = 'round'; for (let i = 0; i < 30; i++) { const an = hh(i, 1) * TAU, r0 = R * 1.02, l = 30 + hh(i, 2) * 110 * Math.min(1, R / 300); g.strokeStyle = i % 3 ? C.amb : C.teal; g.lineWidth = 3 + hh(i, 3) * 6;
      g.beginPath(); g.moveTo(c[0] + Math.cos(an) * r0, c[1] + Math.sin(an) * r0); g.lineTo(c[0] + Math.cos(an) * (r0 + l), c[1] + Math.sin(an) * (r0 + l)); g.stroke(); } g.restore(); }
  FK.shot({ id: 'film', assets: [], draw(g, T) {
    if (!PAPER) PAPER = paper(); TT = T; bt = Math.floor(T * 8); const i = idx(T), w = T - B[i].s;
    if (i > 0 && w < .9) { SC[i - 1](g, T - B[i - 1].s); wipe(g, i, T); } else SC[i](g, w);
  } });
})();
