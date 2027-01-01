// vox-map collage: pieces drawn fully in code (grayscale, halftone, white scissor edge, offset shadow) and the paper
// text (title card, tags, ransom letters, beige sheet). Sprites are rendered once per kind; everything pins to screen px.
(() => {
  const FK = window.FK, V = (FK.vox_ = FK.vox_ || {});
  V.collage = (T, W, H) => {
    const C = T.palette, P = T.paper, F = T.fonts, hash = FK.hash, noise = FK.noise, A = T.anim, PI = Math.PI;
    const gray = v => `rgb(${v},${v},${v})`, ST = [], SP = {};
    const lg = (g, x0, y0, x1, y1, s) => { const r = g.createLinearGradient(x0, y0, x1, y1); s.forEach(([o, v]) => r.addColorStop(o, gray(v))); return r; };
    const rg = (g, x, y, r1, s) => { const r = g.createRadialGradient(x - r1 * 0.3, y - r1 * 0.3, 2, x, y, r1); s.forEach(([o, v]) => r.addColorStop(o, gray(v))); return r; };
    const tint = (c, col) => { const o = FK.mk(c.width, c.height), x = o.getContext('2d'); x.drawImage(c, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = col; x.fillRect(0, 0, c.width, c.height); return o; };
    const halftone = c => { // 5 px dot screen at 45 deg mixed at 34 %, contrast 1.25, grain
      const x = c.getContext('2d'), w = c.width, d = x.getImageData(0, 0, w, c.height), a = d.data, rnd = FK.rand(7), s = P.halftone, th = (P.ht_deg * PI) / 180;
      for (let i = 0, p = 0; i < a.length; i += 4, p++) {
        if (!a[i + 3]) continue;
        const px = (p % w) + 0.5, py = ((p / w) | 0) + 0.5, l = FK.clamp((a[i] / 255 - 0.5) * P.contrast + 0.5);
        const u = px * Math.cos(th) + py * Math.sin(th), v = -px * Math.sin(th) + py * Math.cos(th);
        const dist = Math.hypot(((u % s) + s) % s - s / 2, ((v % s) + s) % s - s / 2), bin = dist < s * 0.564 * Math.sqrt(1 - l) ? 0 : 255;
        a[i] = a[i + 1] = a[i + 2] = (1 - P.ht_mix) * l * 255 + P.ht_mix * bin + (rnd() - 0.5) * 22;
      }
      x.putImageData(d, 0, 0);
    };
    const make = (w, h, ax, ay, draw, ht = true) => { // figure -> halftone -> scissor edge (7 px, wobbly) -> shadow
      const pad = 30, c0 = FK.mk(w, h), g0 = c0.getContext('2d'); draw(g0);
      if (ht) halftone(c0);
      const e = FK.mk(w + 2 * pad, h + 2 * pad), ge = e.getContext('2d'), wh = tint(c0, C.white);
      for (let i = 0; i < 40; i++) { const a = (i / 40) * 2 * PI, r = P.scissor + 1.6 * noise(i * 0.9, 4, 3); ge.drawImage(wh, pad + Math.cos(a) * r, pad + Math.sin(a) * r); }
      ge.drawImage(wh, pad, pad);
      const c = FK.mk(e.width, e.height), g = c.getContext('2d');
      g.save(); g.globalAlpha = P.shadow_a; g.filter = `blur(${P.shadow_blur}px)`; g.drawImage(tint(e, C.ink), P.shadow[0], P.shadow[1]); g.restore();
      g.drawImage(e, 0, 0); g.drawImage(c0, pad, pad);
      return { c, ax: ax + pad, ay: ay + pad };
    };
    const person = (kind, sad) => g => { // feet at (150, 420); head drops and slumps when sad
      const robe = { king: 70, sailor: 120, merchant: 95 }[kind], body = () => { g.beginPath(); g.moveTo(80, 188); g.quadraticCurveTo(150, 160, 220, 188); g.lineTo(256, 416); g.lineTo(44, 416); g.closePath(); };
      g.fillStyle = lg(g, 60, 170, 240, 420, [[0, robe + 50], [1, robe - 25]]); body(); g.fill();
      g.save(); body(); g.clip();
      if (kind === 'sailor') for (let y = 200; y < 420; y += 30) { g.fillStyle = gray(225); g.fillRect(0, y, 300, 13); }
      if (kind === 'merchant') { g.fillStyle = gray(30); g.fillRect(0, 318, 300, 18); g.fillStyle = gray(215); g.fillRect(138, 314, 24, 26); g.beginPath(); g.fillStyle = rg(g, 220, 350, 28, [[0, 200], [1, 90]]); g.arc(215, 360, 26, 0, 7); g.fill(); }
      if (kind === 'king') { g.fillStyle = gray(240); for (let i = 0; i < 20; i++) { g.beginPath(); g.ellipse(150, 200 + i * 6, 70 - i * 0.6 - sad * 8, 18, 0, 0, 7); g.fill(); } g.fillStyle = gray(20); for (let i = 0; i < 14; i++) g.fillRect(100 + hash(i, 1) * 100, 195 + hash(i, 2) * 60, 5, 12); }
      g.restore();
      for (const s of [-1, 1]) { g.fillStyle = lg(g, 0, 190, 0, 390, [[0, robe + 20], [1, robe - 40]]); g.beginPath(); g.roundRect(s < 0 ? 22 : 238, 192, 40, 190 - sad * 20, 20); g.fill(); g.beginPath(); g.fillStyle = rg(g, 150 + s * 108, 384 - sad * 20, 22, [[0, 235], [1, 150]]); g.arc(150 + s * 108, 384 - sad * 20, 22, 0, 7); g.fill(); }
      g.save(); g.translate(150 + sad * 8, 112 + sad * 26); g.rotate(sad * 0.28);
      if (kind !== 'sailor') { g.fillStyle = gray(70); g.beginPath(); g.moveTo(-36, 10); g.quadraticCurveTo(0, 90 + (kind === 'king' ? 20 : 0), 36, 10); g.fill(); }
      g.fillStyle = rg(g, 0, 0, 52, [[0, 240], [1, 160]]); g.beginPath(); g.ellipse(0, 0, 40, 47, 0, 0, 7); g.fill();
      g.strokeStyle = gray(25); g.fillStyle = gray(25); g.lineWidth = 3.5; g.lineCap = 'round';
      for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 15, -2, 3.5, 5, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(s * 26, -17 + sad * 7); g.lineTo(s * 7, -19 - sad * 7); g.stroke(); }
      g.beginPath(); g.arc(0, 26 + sad * 12, 12, sad ? PI * 1.15 : 0.1 * PI, sad ? PI * 1.85 : 0.9 * PI); g.stroke();
      if (kind === 'king') { g.fillStyle = lg(g, 0, -80, 0, -36, [[0, 245], [1, 150]]); g.beginPath(); g.moveTo(-34, -38); g.lineTo(-38, -80); g.lineTo(-18, -60); g.lineTo(0, -88); g.lineTo(18, -60); g.lineTo(38, -80); g.lineTo(34, -38); g.closePath(); g.fill(); g.stroke(); }
      if (kind === 'sailor') { g.fillStyle = gray(30); g.beginPath(); g.ellipse(0, -30, 42, 26, 0, PI, 0); g.fill(); g.fillStyle = gray(235); g.fillRect(-42, -32, 84, 9); }
      if (kind === 'merchant') { g.fillStyle = gray(35); g.beginPath(); g.ellipse(0, -36, 66, 13, 0, 0, 7); g.fill(); g.beginPath(); g.roundRect(-36, -82, 72, 50, 14); g.fill(); }
      g.restore();
    };
    const ship = g => { // galleon, bow right
      g.lineJoin = 'round'; g.strokeStyle = gray(25); g.lineWidth = 4;
      for (const [x, top, hw] of [[150, 30, 62], [255, 14, 70], [360, 62, 52]]) {
        g.fillStyle = gray(70); g.fillRect(x - 4, top, 8, 235 - top);
        for (const [y0, y1] of [[top + 14, top + (235 - top) * 0.45], [top + (235 - top) * 0.5, 215]]) {
          g.fillStyle = lg(g, x - hw, 0, x + hw, 0, [[0, 215], [0.5, 250], [1, 200]]); g.beginPath(); g.moveTo(x - hw, y0); g.lineTo(x + hw, y0);
          g.lineTo(x + hw - 4, y1); g.quadraticCurveTo(x, y1 + 16, x - hw + 4, y1); g.closePath(); g.fill(); g.stroke();
          g.lineWidth = 1.5; g.beginPath(); for (let k = -2; k <= 2; k++) { g.moveTo(x + k * hw * 0.4, y0); g.lineTo(x + k * hw * 0.4, y1 + 7); } g.stroke(); g.lineWidth = 4;
        }
        g.fillStyle = gray(30); g.beginPath(); g.moveTo(x + 4, top); g.lineTo(x + 40, top + 8); g.lineTo(x + 4, top + 18); g.fill();
      }
      g.fillStyle = lg(g, 0, 230, 0, 345, [[0, 120], [1, 40]]); g.beginPath(); g.moveTo(40, 225); g.lineTo(125, 225); g.lineTo(130, 240); g.lineTo(405, 240); g.lineTo(450, 205);
      g.quadraticCurveTo(440, 300, 380, 336); g.quadraticCurveTo(210, 372, 60, 330); g.quadraticCurveTo(36, 280, 40, 225); g.fill(); g.stroke();
      g.strokeStyle = gray(200); g.lineWidth = 2.5; for (const y of [262, 292]) { g.beginPath(); g.moveTo(52, y); g.quadraticCurveTo(220, y + 38, 410, y - 20); g.stroke(); }
      g.fillStyle = gray(235); for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(70 + i * 16, 248, 4, 0, 7); g.fill(); }
      g.strokeStyle = gray(25); g.lineWidth = 5; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(30 + i * 52, 354, 24, PI * 1.1, PI * 1.9); g.stroke(); }
    };
    const doc = g => { // engraved line art on sheet paper; no halftone
      g.fillStyle = C.sheet; g.fillRect(0, 0, 300, 380); g.strokeStyle = C.ink; g.lineWidth = 3; g.strokeRect(14, 14, 272, 352); g.lineWidth = 1.2; g.strokeRect(22, 22, 256, 336);
      g.lineWidth = 3; g.beginPath(); g.moveTo(80, 60); g.lineTo(220, 60); g.stroke(); g.lineWidth = 1.5; g.beginPath(); g.moveTo(110, 74); g.lineTo(190, 74);
      for (let i = 0; i < 11; i++) { const y = 104 + i * 19, w = 190 + hash(i, 5) * 50; g.moveTo(40, y); g.lineTo(40 + (i === 10 ? w * 0.5 : w), y); }
      g.stroke(); g.beginPath(); g.arc(225, 318, 28, 0, 7); g.arc(225, 318, 20, 0, 7); g.stroke(); g.beginPath(); g.moveTo(40, 322); g.bezierCurveTo(60, 296, 80, 340, 100, 312); g.bezierCurveTo(112, 300, 126, 330, 150, 318); g.stroke();
      g.lineWidth = 8; g.globalAlpha = 0.07; g.beginPath(); g.moveTo(0, 190); g.lineTo(300, 190); g.stroke();
    };
    const coins = g => {
      g.strokeStyle = gray(25); g.lineWidth = 3;
      [[70, 4], [140, 8], [205, 5]].forEach(([x, n]) => { for (let i = 0; i < n; i++) { const y = 210 - i * 16; g.fillStyle = lg(g, x - 42, 0, x + 42, 0, [[0, 150], [0.4, 245], [1, 120]]); g.beginPath(); g.ellipse(x, y + 12, 42, 13, 0, 0, PI); g.lineTo(x - 42, y); g.ellipse(x, y, 42, 13, 0, PI, 0, true); g.closePath(); g.fill(); g.stroke(); }
        g.fillStyle = gray(240); g.beginPath(); g.ellipse(x, 210 - n * 16 + 16, 42, 13, 0, 0, 7); g.fill(); g.stroke(); });
    };
    const sack = g => {
      g.fillStyle = rg(g, 120, 160, 120, [[0, 240], [0.7, 175], [1, 105]]); g.strokeStyle = gray(25); g.lineWidth = 3.5; g.beginPath(); g.moveTo(88, 70); g.bezierCurveTo(20, 150, 4, 250, 60, 280);
      g.quadraticCurveTo(120, 296, 180, 280); g.bezierCurveTo(236, 250, 220, 150, 152, 70); g.quadraticCurveTo(120, 84, 88, 70); g.fill(); g.stroke();
      g.fillStyle = gray(215); g.beginPath(); g.moveTo(92, 72); g.lineTo(70, 24); g.quadraticCurveTo(120, 50, 170, 24); g.lineTo(148, 72); g.fill(); g.stroke();
      g.lineWidth = 8; g.strokeStyle = gray(45); g.beginPath(); g.moveTo(86, 76); g.quadraticCurveTo(120, 90, 154, 76); g.stroke(); g.lineWidth = 1.8; g.strokeStyle = gray(60);
      g.beginPath(); for (const x of [60, 100, 140, 180]) { g.moveTo(x, 150); g.quadraticCurveTo(x + 12, 200, x - 6, 262); } g.stroke();
    };
    const cut = (w, h, ax, ay, draw) => { // a film-local piece (V.pieces): grey art, 45 deg dot screen, white scissor edge, offset shadow; no grain, so it is deterministic
      const pad = 30, c0 = FK.mk(w, h), g0 = c0.getContext('2d'); draw(g0);
      const d = g0.getImageData(0, 0, w, h), a = d.data, q = P.halftone;
      for (let i = 0, p = 0; i < a.length; i += 4, p++) {
        if (!a[i + 3]) continue;
        const x = (p % w) + 0.5, y = ((p / w) | 0) + 0.5, l = FK.clamp((a[i] / 255 - 0.5) * P.contrast + 0.5), u = (x + y) * 0.7071, v = (y - x) * 0.7071;
        const dd = Math.hypot(((u % q) + q) % q - q / 2, ((v % q) + q) % q - q / 2);
        a[i] = a[i + 1] = a[i + 2] = (1 - P.ht_mix) * l * 255 + P.ht_mix * (dd < q * 0.564 * Math.sqrt(1 - l) ? 0 : 255);
      }
      g0.putImageData(d, 0, 0);
      const e = FK.mk(w + 2 * pad, h + 2 * pad), ge = e.getContext('2d'), wh = tint(c0, C.white);
      for (let i = 0; i < 40; i++) { const a = (i / 40) * 2 * PI, r = P.scissor + 1.6 * noise(i * 0.9, 4, 3); ge.drawImage(wh, pad + Math.cos(a) * r, pad + Math.sin(a) * r); }
      const c = FK.mk(e.width, e.height), g = c.getContext('2d');
      g.save(); g.globalAlpha = P.shadow_a; g.filter = `blur(${P.shadow_blur}px)`; g.drawImage(tint(e, C.ink), P.shadow[0], P.shadow[1]); g.restore();
      g.drawImage(e, 0, 0); g.drawImage(c0, pad, pad); return { c, ax: ax + pad, ay: ay + pad };
    };
    const KIND = { king: [300, 430, 150, 420], sailor: [300, 430, 150, 420], merchant: [300, 430, 150, 420], ship: [470, 390, 235, 300], document: [300, 380, 150, 190], coins: [260, 240, 130, 232], sack: [240, 300, 120, 285] };
    const sprite = (kind, sad) => {
      const k = kind + (sad ? '_sad' : ''), [w, h, ax, ay] = KIND[kind] || (() => { throw new Error('unknown piece ' + kind); })();
      return SP[k] || (SP[k] = make(w, h, ax, ay, { ship, document: doc, coins, sack }[kind] || person(kind, sad ? 1 : 0), kind !== 'document'));
    };
    const slap = k => A.slap[Math.min(A.slap.length - 1, Math.floor(k / A.twos))]; // scale 1.1 -> .98 -> 1, no fade
    const boil = (seed, f) => { const s = Math.floor(f / A.boil_every) % A.boil_seeds, r = n => (hash(seed * 7 + n, s) - 0.5) * 2; return [r(1) * A.boil_px, r(2) * A.boil_px, (r(3) * A.boil_deg * PI) / 180]; };
    const shadow = g => { g.shadowColor = `rgba(29,28,32,${P.shadow_a})`; g.shadowOffsetX = P.shadow[0]; g.shadowOffsetY = P.shadow[1]; g.shadowBlur = P.shadow_blur; };
    const place = (g, x, y, k, seed, f, rot = 0, s = 1) => { const [bx, by, br] = boil(seed, f); g.translate(x + bx, y + by); g.rotate(rot + br); g.scale(s * slap(k), s * slap(k)); };
    const tile = (g, ch, i, cx, cy, rot, S, seed, k, f) => { // one cut-paper ransom letter
      const fn = [`bold ${S}px "${F.serif}"`, `${S}px "${F.display}"`, `${S}px "${F.type}"`][i % 3], bg = Math.floor(hash(seed, i) * 3), w = S * 0.9, h = S * 1.15;
      g.save(); place(g, cx, cy, k, seed + i, f, rot); shadow(g); g.fillStyle = C.white; g.fillRect(-w / 2 - 4, -h / 2 - 4, w + 8, h + 8);
      g.shadowColor = 'transparent'; g.fillStyle = [C.ink, C.sheet, C.yellow][bg]; g.fillRect(-w / 2, -h / 2, w, h);
      g.fillStyle = bg ? C.ink : C.sheet; g.font = fn; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(ch, 0, S * 0.05); g.restore();
    };
    const when = (n, seed) => { const a = [0]; for (let j = 1; j < n; j++) a.push(a[j - 1] + T.ransom.every[0] + (hash(seed, j) > 0.5 ? 1 : 0)); return a; };
    const ransom = (g, text, x, y, k, seed, f, S = 96) => { // one letter every 3-4 frames
      if (typeof text !== 'string') return { x0: x, x1: x, y };
      const chars = [...text], n = chars.length, w = S * 0.9 + 9, at = when(n, seed);
      chars.forEach((ch, j) => { if (k >= at[j] && ch !== ' ') tile(g, ch, j, x + (j - (n - 1) / 2) * w, y + (hash(seed, j + 9) - 0.5) * 12, (hash(seed, j + 3) - 0.5) * 0.17, S, seed, k - at[j], f); });
      return { x0: x - (n * w) / 2, x1: x + (n * w) / 2, y };
    };
    const tag = (g, text, x, y, k, seed, f, size = 24) => { // yellow paper strip, Special Elite, letter-spaced
      if (typeof text !== 'string') return;
      g.save(); g.font = `${size}px "${F.type}"`; g.letterSpacing = '3px'; const w = g.measureText(text).width + 30, h = size + 18;
      place(g, x, y, k, seed, f, (hash(seed, 8) - 0.5) * 0.07); shadow(g); g.fillStyle = C.yellow; g.fillRect(-w / 2, -h / 2, w, h);
      g.shadowColor = 'transparent'; g.fillStyle = C.ink; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 1.5, 2); g.restore();
    };
    const splash = (g, x, y, k, seed) => { // ink splash marks around a piece that has just dropped
      if (k > 10) return; g.fillStyle = C.ink;
      for (let i = 0; i < 7; i++) { const a = hash(seed, i) * 2 * PI, r = 30 + k * 7 + hash(seed, i + 20) * 40; g.beginPath(); g.arc(x + Math.cos(a) * r, y + Math.sin(a) * r * 0.8, (2 + hash(seed, i + 40) * 6) * (1 - k / 12), 0, 7); g.fill(); }
    };
    return {
      piece(g, kind, sad, x, y, k, seed, f, s = 1) {
        const R = V.pieces && V.pieces[kind]; // registered by the film: no splash
        if (R) { const p = SP['~' + kind] || (SP['~' + kind] = cut(...R)); const sd = Math.floor(f / A.boil_every) % A.boil_seeds, r = n => hash(seed * 7 + n, sd) - 0.5, sl = s * slap(k); // same boil as the pack's, in radians (T.extras.boil_rad)
          g.save(); g.translate(x + r(1) * A.boil_px * 2, y + r(2) * A.boil_px * 2); g.rotate(r(3) * T.extras.boil_rad + (hash(seed, 5) - 0.5) * 0.06); g.scale(sl, sl); g.drawImage(p.c, -p.ax, -p.ay); g.restore(); return; }
        const p = sprite(kind, sad); g.save(); place(g, x, y, k, seed, f, (hash(seed, 5) - 0.5) * 0.06, s); g.drawImage(p.c, -p.ax, -p.ay); g.restore();
        if (kind !== 'ship') splash(g, x, y - 80 * s, k, seed);
      },
      tag, ransom, tile,
      title(g, el, k, f) { // 560 px beige card, top left, -1.2 deg; Caslon 68 px typed 1 letter per frame
        const tt = T.title, ls = Array.isArray(el.lines) ? el.lines.filter(l => typeof l === 'string') : [], n = Math.floor(k * tt.letters_per_frame) + 1, h = 74 + ls.length * 82 + (el.date ? 58 : 0);
        g.save(); g.translate(64, 56); g.rotate((tt.rot_deg * PI) / 180); const sc = slap(k); g.scale(sc, sc);
        shadow(g); g.fillStyle = C.sheet; g.fillRect(0, 0, tt.w, h); g.shadowColor = 'transparent';
        g.strokeStyle = C.ink; g.lineWidth = 1.5; g.strokeRect(10, 10, tt.w - 20, h - 20); g.fillStyle = C.ink; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
        let left = n;
        ls.forEach((l, i) => { const chars = [...l], s = Math.min(tt.size, (tt.size * (tt.w - 70)) / (g.font = `${tt.size}px "${F.serif}"`, g.measureText(l).width)); g.font = `${s}px "${F.serif}"`; g.fillText(chars.slice(0, Math.max(0, left)).join(''), 34, 94 + i * 82); left -= chars.length; });
        if (el.date && left > 0) { const date = [...String(el.date)]; g.font = `30px "${F.type}"`; g.letterSpacing = '4px'; g.fillText(date.slice(0, left).join(''), 34, 94 + ls.length * 82 + 4); g.letterSpacing = '0px'; }
        g.restore(); tag(g, 'FIG. 0' + (el.fig || 1), 64 + 70, 62, k, 11, f, 22);
      },
      sheet(g, el, k, f) { // beige sheet bottom-centre: bold Caslon line + ransom word, each shrunk to fit; returns the word's rect
        const word = typeof el.word === 'string' ? el.word : '', line = typeof el.line === 'string' ? el.line : '';
        const w = 1060, h = 250, cx = W / 2, cy = H - 40 - h / 2, n = [...word].length, S = n * (88 * 0.9 + 9) <= w ? 88 : ((w - 40) / n - 9) / 0.9;
        g.save(); place(g, cx, cy, k, 31, f, 0.006); shadow(g); g.fillStyle = C.sheet; g.fillRect(-w / 2, -h / 2, w, h); g.shadowColor = 'transparent';
        g.fillStyle = C.ink; g.font = `bold 52px "${F.serif}"`; const lw = g.measureText(line).width; if (lw > w - 40) g.font = `bold ${(52 * (w - 40)) / lw}px "${F.serif}"`;
        g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(line, 0, -h / 2 + 62); g.restore();
        return ransom(g, word, cx, cy + 52, Math.max(0, k - 8), 32, f, S);
      },
    };
  };
})();
