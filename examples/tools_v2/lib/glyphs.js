// FK.glyphs: 29 flat sticker glyphs. Each (g, s, c, t) draws centred at 0,0 in [-s/2, s/2]. Units: 100 = s. Colours: c.ink, c.fg, c.accent only.
(function () {
  const FK = window.FK, TAU = Math.PI * 2;
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  const poly = (g, p, close) => { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); if (close) g.closePath(); };
  const ell = (g, x, y, rx, ry, rot, a0, a1) => { g.beginPath(); g.ellipse(x, y, rx, ry, rot || 0, a0 || 0, a1 == null ? TAU : a1); };
  const play = (g, x, y, r, c) => { poly(g, [[x - r * .7, y - r], [x + r, y], [x - r * .7, y + r]], true); g.fillStyle = c; g.fill(); g.stroke(); };
  const spark = (g, x, y, r, c) => { g.beginPath(); g.moveTo(x, y - r); g.quadraticCurveTo(x, y, x + r, y); g.quadraticCurveTo(x, y, x, y + r); g.quadraticCurveTo(x, y, x - r, y); g.quadraticCurveTo(x, y, x, y - r); g.closePath(); g.fillStyle = c; g.fill(); g.stroke(); };
  const dot = (g, x, y, r, c, st) => { g.beginPath(); g.arc(x, y, r, 0, TAU); g.fillStyle = c; g.fill(); if (st !== false) g.stroke(); };
  const line = (g, x1, y1, x2, y2) => { g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); };
  const arrow = (g, x1, y1, x2, y2, h) => { const a = Math.atan2(y2 - y1, x2 - x1); line(g, x1, y1, x2, y2); poly(g, [[x2 - h * Math.cos(a - .6), y2 - h * Math.sin(a - .6)], [x2, y2], [x2 - h * Math.cos(a + .6), y2 - h * Math.sin(a + .6)]]); g.stroke(); };
  const box = (g, c, x, y, w, h, r, fill) => { rr(g, x, y, w, h, r); g.fillStyle = fill || c.fg; g.fill(); g.stroke(); };
  const pulse = t => .5 + .5 * Math.sin(t * TAU / 1.6);
  const star = (g, x, y, R, r, n, rot) => { const p = []; for (let i = 0; i < n * 2; i++) { const a = rot + i * Math.PI / n, d = i % 2 ? r : R; p.push([x + d * Math.cos(a), y + d * Math.sin(a)]); } poly(g, p, true); };
  const hatch = (g, x, y, w, h, gap) => { g.save(); rr(g, x, y, w, h, 2); g.clip(); g.lineWidth = 1.8; for (let k = -h; k < w; k += gap) line(g, x + k, y + h, x + k + h, y); g.restore(); };
  const note = (g, x, y, c) => { dot(g, x, y, 7, c.ink); line(g, x + 6, y, x + 6, y - 34); };

  const G = {
    filmkit(g, c, t) {
      box(g, c, -36, -22, 72, 56, 8); box(g, c, -36, -38, 72, 14, 3, c.ink);
      g.fillStyle = c.accent; for (let i = 0; i < 3; i++) { poly(g, [[-26 + i * 22, -38], [-14 + i * 22, -38], [-22 + i * 22, -24], [-34 + i * 22, -24]], true); g.fill(); }
      dot(g, -36, -24, 4, c.accent); spark(g, 20, 10 - 0, 14 + 2 * pulse(t), c.accent);
    },
    hyperframes(g, c, t) {
      g.beginPath(); [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([a, b]) => { g.moveTo(a * 40, b * 14 + -b * -0); }); g.beginPath();
      [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) => { g.moveTo(a * 40, b * 14); g.lineTo(a * 40, b * 40); g.lineTo(a * 14, b * 40); });
      g.stroke(); rr(g, -26, -22, 52, 44, 6); g.fillStyle = c.fg; g.fill(); g.stroke(); play(g, 2, 0, 11, c.accent);
    },
    remotion(g, c, t) {
      box(g, c, -34, -34, 68, 68, 14); play(g, 2, 0, 12, c.accent);
      g.save(); g.rotate(-.5); ell(g, 0, 0, 44, 15, 0, 0, TAU); g.strokeStyle = c.ink; g.stroke(); g.restore();
      const a = t * TAU / 3; g.save(); g.rotate(-.5); dot(g, 44 * Math.cos(a), 15 * Math.sin(a), 5, c.accent); g.restore();
    },
    blender(g, c, t) {
      g.save(); g.rotate(-.45); ell(g, 0, 0, 44, 20); g.stroke(); ell(g, 0, 0, 26, 9); g.stroke(); g.restore();
      dot(g, 0, 0, 15, c.accent); g.beginPath(); g.arc(-4, -4, 7, Math.PI, Math.PI * 1.5); g.strokeStyle = c.fg; g.lineWidth = 2.5; g.stroke();
      g.save(); g.rotate(-.45); const a = t * TAU / 3; dot(g, 44 * Math.cos(a), 20 * Math.sin(a), 4, c.fg); g.restore();
    },
    threejs(g, c, t) {
      const f = [[-30, -18], [14, -18], [14, 26], [-30, 26]], b = [[-14, -34], [32, -34], [32, 10], [-14, 10]];
      poly(g, b, true); g.stroke(); poly(g, f, true); g.fillStyle = c.fg; g.fill(); g.stroke();
      line(g, f[3][0], f[3][1], b[3][0], b[3][1]); g.strokeStyle = c.accent; [0, 1, 2].forEach(i => line(g, f[i][0], f[i][1], b[i][0], b[i][1]));
    },
    lottie(g, c, t) {
      const P = [[-34, 26], [-12, -22], [12, 24], [34, -26]];
      const seg = (k, v) => { const p = P[k], q = P[k + 1], u = 1 - v, x1 = p[0] + 14, x2 = q[0] - 14; return [u*u*u*p[0] + 3*u*u*v*x1 + 3*u*v*v*x2 + v*v*v*q[0], u*u*u*p[1] + 3*u*u*v*p[1] + 3*u*v*v*q[1] + v*v*v*q[1]]; };
      g.beginPath(); g.moveTo(...P[0]); for (let k = 0; k < 3; k++) g.bezierCurveTo(P[k][0] + 14, P[k][1], P[k + 1][0] - 14, P[k + 1][1], P[k + 1][0], P[k + 1][1]); g.stroke();
      P.forEach(p => { poly(g, [[p[0], p[1] - 8], [p[0] + 8, p[1]], [p[0], p[1] + 8], [p[0] - 8, p[1]]], true); g.fillStyle = c.fg; g.fill(); g.stroke(); });
      const u = (t % 3) / 3 * 3, k = Math.min(2, Math.floor(u)), r = seg(k, u - k); dot(g, r[0], r[1], 6, c.accent);
    },
    rembg(g, c, t) {
      box(g, c, -40, -40, 80, 80, 8);
      g.save(); rr(g, -40, -40, 80, 80, 8); g.clip(); g.fillStyle = c.ink; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) if ((i + j) % 2 === 0) g.fillRect(14 + i * 9, -40 + j * 9, 9, 9); g.restore();
      g.fillStyle = c.ink; ell(g, -8, -12, 11, 12); g.fill(); g.beginPath(); g.moveTo(-32, 30); g.quadraticCurveTo(-32, 4, -8, 4); g.quadraticCurveTo(16, 4, 16, 30); g.closePath(); g.fill();
      g.save(); g.strokeStyle = c.accent; g.lineWidth = 3.5; g.setLineDash([6, 5]); g.lineDashOffset = -t * 12; g.beginPath(); g.arc(-8, -12, 18, 0, TAU); g.stroke(); g.beginPath(); g.moveTo(-38, 32); g.quadraticCurveTo(-38, -2, -8, -2); g.quadraticCurveTo(22, -2, 22, 32); g.stroke(); g.restore();
    },
    realesrgan(g, c, t) {
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { g.fillStyle = (i + j) % 2 ? c.fg : c.ink; g.fillRect(-42 + i * 9, 6 + j * 9, 9, 9); } g.lineWidth = 3; g.strokeRect(-42, 6, 27, 27); g.lineWidth = 5;
      arrow(g, -10, 22, 6, 10, 9);
      box(g, c, 2, -40, 42, 60, 6); g.beginPath(); g.moveTo(10, 8); g.quadraticCurveTo(20, -30, 36, -30); g.stroke(); dot(g, 30, -14, 5, c.accent);
      g.strokeStyle = c.accent; line(g, 12, 34, 17, 26); line(g, 17, 26, 17, 40); line(g, 12, 36, 22, 36); line(g, 30, 28, 42, 40); line(g, 42, 28, 30, 40);
    },
    effectcraft(g, c, t) {
      [[-26, -22, c.fg], [-18, -12, c.fg], [-10, -2, c.fg]].forEach(([x, y, f], i) => { g.fillStyle = i < 2 ? c.fg : c.fg; box(g, c, x, y - 6, 46, 40, 7); });
      g.fillStyle = c.accent; spark(g, 16, 8 - 6 + 4, 22 + 3 * pulse(t), c.accent); spark(g, 36, -26, 9, c.accent);
    },
    mengto(g, c, t) {
      box(g, c, -38, -14, 76, 52, 6); const lift = 3 * Math.sin(t * 3) ** 2;
      g.save(); g.translate(-38, -16); g.rotate(-.18 - lift * .01); box(g, c, 0, -16, 76, 15, 3, c.ink);
      g.fillStyle = c.accent; for (let i = 0; i < 4; i++) { poly(g, [[6 + i * 19, -15], [16 + i * 19, -15], [10 + i * 19, -2], [0 + i * 19, -2]], true); g.fill(); } g.restore();
      line(g, -28, 4, 28, 4); line(g, -28, 16, 6, 16); line(g, -28, 28, 18, 28);
    },
    unslop(g, c, t) {
      box(g, c, -34, -38, 68, 76, 8); g.strokeStyle = c.ink; g.globalAlpha = .5; line(g, -22, 18, 22, 18); line(g, -22, 28, 10, 28); g.globalAlpha = 1;
      line(g, -22, -26, 0, -26); line(g, -22, -16, -4, -16);
      g.save(); rr(g, -34, -38, 68, 76, 8); g.clip(); g.strokeStyle = c.accent; g.lineWidth = 9; line(g, -40, 40, 40, -40); g.restore();
      spark(g, 22, -22, 11 + 2 * pulse(t), c.accent);
    },
    comfyui(g, c, t) {
      const w = (x1, y1, x2, y2) => { g.beginPath(); g.moveTo(x1, y1); g.bezierCurveTo(x1 + 18, y1, x2 - 18, y2, x2, y2); g.stroke(); };
      g.strokeStyle = c.accent; w(-14, -26, 14, -5); w(-14, 26, 14, 5); g.strokeStyle = c.ink;
      box(g, c, -42, -38, 28, 24, 6); box(g, c, -42, 14, 28, 24, 6); box(g, c, 14, -12, 28, 24, 6);
      [[-14, -26], [-14, 26], [14, -5], [14, 5]].forEach(p => dot(g, p[0], p[1], 4.5, c.accent)); const u = (t % 2) / 2; dot(g, -14 + 28 * u, -26 + 21 * u * u * (3 - 2 * u), 3, c.ink, false);
    },
    remotionskills(g, c, t) {
      g.beginPath(); g.moveTo(0, -24); g.quadraticCurveTo(-18, -34, -42, -28); g.lineTo(-42, 26); g.quadraticCurveTo(-18, 20, 0, 32); g.quadraticCurveTo(18, 20, 42, 26); g.lineTo(42, -28); g.quadraticCurveTo(18, -34, 0, -24); g.closePath(); g.fillStyle = c.fg; g.fill(); g.stroke(); line(g, 0, -24, 0, 32);
      play(g, 22, -2, 9, c.accent); line(g, -34, -14, -10, -12); line(g, -34, -2, -10, 0); line(g, -34, 10, -16, 11);
    },
    impeccable(g, c, t) {
      g.beginPath(); g.arc(0, 0, 32, 0, TAU); g.fillStyle = c.fg; g.fill(); g.stroke();
      [[0, -44, 0, -20], [0, 20, 0, 44], [-44, 0, -20, 0], [20, 0, 44, 0]].forEach(a => line(g, ...a));
      g.strokeStyle = c.accent; g.lineWidth = 7; g.beginPath(); g.moveTo(-14, 2); g.lineTo(-4, 13); g.lineTo(16, -12); g.stroke();
    },
    taste(g, c, t) {
      g.beginPath(); g.moveTo(-4, -38); g.bezierCurveTo(-44, -38, -46, 20, -14, 34); g.bezierCurveTo(4, 40, 0, 20, 14, 18); g.bezierCurveTo(30, 16, 44, 8, 40, -10); g.bezierCurveTo(36, -30, 20, -38, -4, -38); g.closePath(); g.fillStyle = c.fg; g.fill(); g.stroke();
      dot(g, 20, 6, 6, c.fg); dot(g, -24, -12, 7, c.accent); dot(g, -4, -24, 7, c.ink); dot(g, -26, 10, 7, c.fg);
    },
    hallmark(g, c, t) {
      g.beginPath(); g.moveTo(-14, 24); g.lineTo(-24, 46); g.lineTo(-14, 40); g.lineTo(-6, 46); g.lineTo(0, 28); g.closePath(); g.fillStyle = c.accent; g.fill(); g.stroke();
      g.beginPath(); g.moveTo(14, 24); g.lineTo(24, 46); g.lineTo(14, 40); g.lineTo(6, 46); g.lineTo(0, 28); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); for (let i = 0; i <= 96; i++) { const a = i / 96 * TAU, r = 31 + 4 * Math.cos(a * 12); const x = r * Math.cos(a), y = -8 + r * Math.sin(a); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.closePath(); g.fillStyle = c.fg; g.fill(); g.stroke();
      star(g, 0, -8, 17, 7, 5, -Math.PI / 2 + Math.sin(t * 2) * .05); g.fillStyle = c.accent; g.fill(); g.stroke();
    },
    ffmpeg(g, c, t) {
      box(g, c, -44, -26, 88, 52, 6, c.ink); g.fillStyle = c.fg; for (let i = 0; i < 6; i++) { rr(g, -38 + i * 14, -22, 7, 7, 2); g.fill(); rr(g, -38 + i * 14, 15, 7, 7, 2); g.fill(); }
      g.fillStyle = c.fg; g.fillRect(-38, -10, 76, 20); g.lineWidth = 3; g.strokeRect(-38, -10, 76, 20); g.lineWidth = 5; line(g, -13, -10, -13, 10); line(g, 13, -10, 13, 10);
      const x = -38 + 76 * ((t / 2) % 1); g.strokeStyle = c.accent; g.lineWidth = 5; line(g, x, -40, x, 40); dot(g, x, -40, 4, c.accent);
    },
    mstill(g, c, t) {
      box(g, c, -40, -34, 80, 68, 6); g.lineWidth = 3.5; g.strokeRect(-30, -24, 60, 48); g.lineWidth = 5;
      g.save(); g.beginPath(); g.rect(-30, -24, 60, 48); g.clip(); g.fillStyle = c.ink; poly(g, [[-34, 26], [-14, -6], [-2, 12], [10, -2], [34, 26]], true); g.fill(); g.restore();
      dot(g, 14, -12, 6 + pulse(t), c.accent);
    },
    mclip(g, c, t) {
      box(g, c, -40, -38, 80, 56, 8); play(g, 2, -10, 14, c.accent);
      [-22, 0, 22].forEach((x, i) => line(g, x, 28, x, 36 + (i === 1 ? 4 : 0)));
      const x = -22 + 22 * Math.floor((t * 2) % 3); g.strokeStyle = c.accent; line(g, x, 28, x, 40);
    },
    mmusic(g, c, t) {
      g.beginPath(); g.moveTo(-8, -34); g.lineTo(-8, 22); g.stroke(); g.beginPath(); g.moveTo(-8, -34); g.quadraticCurveTo(14, -34, 16, -14); g.stroke();
      ell(g, -18, 24, 13, 10, -.3); g.fillStyle = c.ink; g.fill();
      g.strokeStyle = c.accent; [22, 30, 38].forEach((x, i) => { const h = [8, 22, 14][i] * (.7 + .3 * Math.sin(t * 5 + i * 2)); line(g, x, 12 - h, x, 12 + h); });
    },
    flowdrop(g, c, t) {
      const d = 4 * Math.abs(Math.sin(t * 3)); arrow(g, 0, -42 + d, 0, -8 + d, 14);
      g.beginPath(); g.moveTo(-42, 36); g.lineTo(-42, -2); g.lineTo(-24, -2); g.lineTo(-18, 6); g.lineTo(32, 6); g.lineTo(32, 36); g.closePath(); g.fillStyle = c.fg; g.fill(); g.stroke();
      poly(g, [[-42, 38], [-30, 14], [46, 14], [34, 38]], true); g.fillStyle = c.accent; g.fill(); g.stroke();
    },
    cheapfirst(g, c, t) {
      line(g, -22, -40, -22, 40); line(g, 22, -40, 22, 40); [-24, 0].forEach(y => line(g, -22, y, 22, y));
      g.strokeStyle = c.accent; g.lineWidth = 8; line(g, -22, 24, 22, 24); g.strokeStyle = c.ink; g.lineWidth = 5;
      const d = 3 * Math.sin(t * 4); arrow(g, 38, 30 - d, 38, -22 - d, 10);
    },
    budget(g, c, t) {
      dot(g, 14, -4, 26, c.fg); g.beginPath(); g.arc(14, -4, 17, 0, TAU); g.lineWidth = 3; g.stroke(); g.lineWidth = 5; line(g, 14, -12, 14, 4);
      line(g, -34, 40, -34, 10); g.save(); g.translate(-34, 14); g.rotate(-.12 + .03 * Math.sin(t * 3)); box(g, c, 0, -8, 76, 16, 3); g.beginPath(); g.rect(0, -8, 76, 16); g.clip(); g.fillStyle = c.accent; for (let i = 0; i < 6; i++) { poly(g, [[i * 14, 8], [i * 14 + 7, 8], [i * 14 + 14, -8], [i * 14 + 7, -8]], true); g.fill(); } g.restore();
      box(g, c, -42, 30, 16, 12, 3, c.ink);
    },
    cache(g, c, t) {
      [-24, -2, 20].forEach((y, i) => { g.beginPath(); g.moveTo(-34, y); g.lineTo(-34, y + 14); g.ellipse(0, y + 14, 34, 11, 0, Math.PI, 0, true); g.lineTo(34, y); g.closePath(); g.fillStyle = c.fg; g.fill(); g.stroke(); ell(g, 0, y, 34, 11); g.fillStyle = i === 0 ? c.accent : c.fg; g.fill(); g.stroke(); });
      g.strokeStyle = c.ink; g.lineWidth = 6; g.beginPath(); g.moveTo(-9, -24); g.lineTo(-2, -18); g.lineTo(11, -30); g.stroke();
    },
    paper(g, c, t) {
      g.save(); rr(g, -42, -42, 84, 84, 6); g.clip(); g.fillStyle = c.fg; g.fillRect(-45, -45, 90, 90);
      const hill = (y, a, f, fill) => { g.beginPath(); g.moveTo(-46, 46); for (let x = -46; x <= 46; x += 4) g.lineTo(x, y + a * Math.sin(x * f)); g.lineTo(46, 46); g.closePath(); g.fillStyle = fill; g.fill(); g.stroke(); };
      hill(-2, 10, .09, c.fg); hill(12, 9, .07 + 0.01, c.accent); hill(26, 7, .1, c.ink); g.restore();
      rr(g, -42, -42, 84, 84, 6); g.stroke();
      g.beginPath(); g.arc(18, -22, 11, 0, TAU); g.fillStyle = c.ink; g.fill(); g.beginPath(); g.arc(23, -26, 10, 0, TAU); g.fillStyle = c.fg; g.fill();
            g.strokeStyle = c.ink; g.globalCompositeOperation = 'source-over'; g.beginPath(); g.moveTo(-44, 36); g.lineTo(-38, 40); g.lineTo(-32, 35); g.lineTo(-24, 41); g.lineTo(-18, 38); g.stroke();
    },
    glsl(g, c, t) {
      box(g, c, -42, -4, 84, 42, 4); g.strokeStyle = c.ink; hatch(g, -42, -4, 84, 42, 9);
      g.strokeStyle = c.accent; g.lineWidth = 6; g.beginPath(); for (let x = -42; x <= 42; x += 3) { const y = -14 + 9 * Math.sin((x / 84 * 2 + t * .5) * TAU); x === -42 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
      g.strokeStyle = c.ink; g.lineWidth = 5; dot(g, -30, -32, 7, c.fg);
    },
    loop(g, c, t) {
      const a = t * TAU / 4; [0, Math.PI].forEach(o => { g.beginPath(); g.arc(0, 0, 32, a + o + .35, a + o + Math.PI - .35); g.stroke(); const e = a + o + Math.PI - .35, x = 32 * Math.cos(e), y = 32 * Math.sin(e); g.save(); g.translate(x, y); g.rotate(e + Math.PI / 2); poly(g, [[-8, -2], [0, 10], [8, -2]], true); g.fillStyle = c.ink; g.fill(); g.stroke(); g.restore(); });
      g.strokeStyle = c.accent; g.lineWidth = 7; g.beginPath(); g.moveTo(-11, 1); g.lineTo(-3, 10); g.lineTo(12, -9); g.stroke();
    },
    ingredients(g, c, t) {
      dot(g, -34, -26, 9, c.fg); box(g, c, -43, -9, 18, 18, 3, c.fg); poly(g, [[-34, 18], [-43, 36], [-25, 36]], true); g.fillStyle = c.accent; g.fill(); g.stroke();
      [-26, 0, 27].forEach(y => arrow(g, -20, y, 0, y * .4, 8));
      box(g, c, 4, -34, 40, 68, 5); line(g, 12, -22, 36, -22); line(g, 12, -10, 36, -10); line(g, 12, 2, 28, 2); dot(g, 24, 20, 6, c.accent);
    },
    providers(g, c, t) {
      const d = 4 * Math.sin(t * 3) ** 2;
      g.save(); g.translate(-d, 0); line(g, -46, 0, -40, 0); box(g, c, -40, -16, 26, 32, 8); line(g, -14, -8, -2, -8); line(g, -14, 8, -2, 8); g.restore();
      g.save(); g.translate(d, 0); box(g, c, 8, -20, 36, 40, 8, c.accent); line(g, 14, -8, 24, -8); line(g, 14, 8, 24, 8); g.restore();
    },
    codeanim(g, c, t) {
      box(g, c, -44, -30, 88, 60, 6); poly(g, [[-12, -12], [-26, 0], [-12, 12]]); g.stroke(); poly(g, [[12, -12], [26, 0], [12, 12]]); g.stroke();
      line(g, 5, -17, -5, 17); dot(g, -34, -22, 3, c.accent, false); dot(g, -25, -22, 3, c.accent, false);
    },
    grammar(g, c, t) {
      box(g, c, -40, -14, 80, 50, 4); g.save(); g.translate(-40, -14); g.rotate(-.3 + .12 * Math.sin(t * 3)); box(g, c, 0, -20, 80, 16, 3, c.accent); line(g, 20, -20, 12, -4); line(g, 44, -20, 36, -4); g.restore();
      line(g, -14, -14, -14, 36); line(g, 12, -14, 12, 36); line(g, -40, 8, 40, 8);
    },
    chatimg(g, c, t) {
      box(g, c, -44, -34, 88, 58, 10); poly(g, [[-22, 24], [-26, 42], [-4, 24]], true); g.fillStyle = c.fg; g.fill(); g.stroke();
      poly(g, [[-32, 12], [-14, -14], [-2, 2], [10, -8], [32, 12]], true); g.fillStyle = c.accent; g.fill(); g.stroke(); dot(g, 24, -18, 6, c.fg);
    },
    gflow(g, c, t) {
      box(g, c, -44, -30, 88, 60, 8); play(g, -14, 0, 16, c.accent);
      [-14, 0, 14].forEach((y, i) => dot(g, 32, y, 5, i === Math.floor(t * 2) % 3 ? c.ink : c.accent));
    },
    mapx(g, c, t) {
      poly(g, [[-44, -26], [-15, -34], [15, -26], [44, -34], [44, 26], [15, 34], [-15, 26], [-44, 34]], true); g.fillStyle = c.fg; g.fill(); g.stroke();
      line(g, -15, -33, -15, 27); line(g, 15, -27, 15, 33); const b = 3 * Math.abs(Math.sin(t * 4));
      poly(g, [[3, -10 - b], [17, -10 - b], [10, 12 - b]], true); g.fillStyle = c.accent; g.fill(); g.stroke(); dot(g, 10, -14 - b, 8, c.accent);
    },
    reach(g, c, t) {
      box(g, c, -24, -42, 48, 84, 9); [[-15, 14, 10], [-4, 4, 20], [7, -8, 32]].forEach(([x, y, h]) => box(g, c, x, y + 24 - h + 12, 8, h, 2, c.accent));
      arrow(g, -16, 8, 14, -22, 9); line(g, -8, -34, 8, -34);
    },
    matchcut(g, c, t) {
      const k = 6 * Math.sin(t * 3); dot(g, -17 - k, 0, 25, c.fg); dot(g, 17 + k, 0, 25, c.accent); g.save(); g.beginPath(); g.arc(-17 - k, 0, 25, 0, TAU); g.clip(); dot(g, 17 + k, 0, 25, c.accent); g.restore();
    },
    iris(g, c, t) { // the director bot: one lens eye, a clapper antenna
      box(g, c, -34, -22, 68, 54, 12); line(g, 0, -22, 0, -34); box(g, c, -12, -46, 24, 12, 2, c.ink); hatch(g, -12, -46, 24, 12, 8);
      dot(g, -15, 0, 8, c.ink); ell(g, 14, 0, 14, 14); g.fillStyle = c.ink; g.fill(); g.stroke(); star(g, 14, 0, 9, 4, 6, pulse(t) * .6); g.fillStyle = c.accent; g.fill(); line(g, -14, 22, 14, 22);
    },
    wren(g, c, t) { // the writer bot: a quill, round eyes
      box(g, c, -34, -18, 68, 52, 14); line(g, -6, -18, -10, -30); line(g, 6, -18, 10, -30); dot(g, -14, 2, 7, c.ink); dot(g, 14, 2, 7, c.ink); line(g, -10, 22, 10, 22);
      poly(g, [[22, -22], [50, -54], [44, -28]], true); g.fillStyle = c.accent; g.fill(); g.stroke(); line(g, 22, -22, 34, -38);
    },
    rook(g, c, t) { // the orchestrator bot: a battlement head, square eyes
      box(g, c, -34, -20, 68, 54, 6); for (let i = 0; i < 3; i++) box(g, c, -34 + i * 25, -38, 18, 18, 2, i === 1 ? c.accent : c.fg);
      box(g, c, -20, -4, 12, 12, 2, c.ink); box(g, c, 8, -4, 12, 12, 2, c.ink); line(g, -12, 20, 12, 20);
    },
    voxmap(g, c, t) {
      ell(g, 0, 0, 38, 38); g.fillStyle = c.fg; g.fill(); g.stroke(); ell(g, 0, 0, 16, 38); g.stroke(); line(g, -38, 0, 38, 0); line(g, -30, -20, 30, -20); line(g, -30, 20, 30, 20);
      arrow(g, -34, 30, 30, -24, 9);
    },
    cutmusic(g, c, t) {
      for (let i = 0; i < 7; i++) { const h = 14 + 40 * Math.abs(Math.sin(t * 5 + i * 1.1)) * (1 - Math.abs(i - 3) / 5); box(g, c, -42 + i * 13, -h / 2, 9, h, 3, i % 2 ? c.accent : c.fg); }
    },
  };
  FK.glyphs = {};
  Object.keys(G).forEach(k => { FK.glyphs[k] = (g, s, c, t) => { g.save(); g.scale(s / 100, s / 100); g.lineWidth = 5; g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = c.ink; g.fillStyle = c.fg; G[k](g, c, t || 0); g.restore(); }; });
})();
