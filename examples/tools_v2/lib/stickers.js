// stickers.js: five sticker finishes (glossy, anime cel, holographic, flat die-cut, linocut) drawn in 2D canvas.
// FK.sticker.build(item) -> st (pre-rendered base, silhouette); FK.sticker.draw(g, st, T) draws it landed/landing at world (x, y).
// Every frame is a pure function of T. No Math.random: FK.hash seeds the grain, the rough edge and the sparkles.
(() => {
  const FK = window.FK, TAU = Math.PI * 2, K = 1.5, PAD = 60;
  const PAL = { ink: '#0e0f12', orange: '#ff5a1f', bone: '#efe9dc', brass: '#c8a24a', forest: '#1d4a38', oxblood: '#7b1e2b',
    cobalt: '#1f43c9', chalk: '#d9dde2', mustard: '#f2c230', coral: '#ff6f61' };
  const DARK = new Set(['ink', 'forest', 'oxblood', 'cobalt']);
  const FONT = (w, px, it) => `${w} ${it ? 'italic ' : ''}${px}px Inter, sans-serif`;
  FK.wait.push(document.fonts.load('900 60px Inter'), document.fonts.load('italic 900 60px Inter'), document.fonts.load('800 40px Inter'));
  const shade = (hex, f) => { const n = parseInt(hex.slice(1), 16); // f < 1 darker, > 1 lighter
    const c = [16, 8, 0].map(s => Math.max(0, Math.min(255, Math.round(((n >> s) & 255) * f)))); return `rgb(${c})`; };
  const shapeOf = (g, fin, w, h, seed) => { // sticker body path centred on 0,0
    g.beginPath();
    if (fin === 'linocut') { // carved rough edge: a rounded rect walked with seeded jitter
      const n = 64, pts = [];
      for (let i = 0; i < n; i++) {
        const a = i / n, per = 2 * (w + h); let d = a * per, x, y;
        if (d < w) { x = -w / 2 + d; y = -h / 2; } else if ((d -= w) < h) { x = w / 2; y = -h / 2 + d; }
        else if ((d -= h) < w) { x = w / 2 - d; y = h / 2; } else { d -= w; x = -w / 2; y = h / 2 - d; }
        const j = (FK.hash(i, seed) - .5) * 12; pts.push([x + j * Math.sign(x) * .5, y + j * Math.sign(y) * .5]);
      }
      pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
    } else g.roundRect(-w / 2, -h / 2, w, h, fin === 'flat' ? Math.min(w, h) * .3 : fin === 'holo' ? 64 : fin === 'anime' ? 26 : 52);
  };
  const fit = (g, txt, maxW, px, min, wt, it) => { // largest font <= px whose text fits maxW
    let s = px; g.font = FONT(wt, s, it); while (g.measureText(txt).width > maxW && s > min) g.font = FONT(wt, (s -= 2), it);
    return s;
  };
  const grain = (g, w, h, seed, a) => { for (let i = 0; i < 900; i++) { const x = (FK.hash(i, seed) - .5) * w, y = (FK.hash(i, seed + 9) - .5) * h;
    g.fillStyle = `rgba(60,40,20,${a * FK.hash(i, seed + 3)})`; g.fillRect(x, y, 2, 2); } };
  const label = (g, it, fin, w, h, c) => { // glyph + text of a card sticker, drawn in sticker space
    const ink = DARK.has(it.color) ? '#efe9dc' : '#0e0f12', hook = !it.glyph && !it.swatch;
    if (it.swatch) { // a film-style card: a frame of that film's look over a name plate
      const im = FK.A[it.swatch].el, fw = w - 36, fh = h * .76, fx = -w / 2 + 18, fy = -h / 2 + 18, sc = Math.max(fw / im.width, fh / im.height);
      g.save(); g.beginPath(); g.roundRect(fx, fy, fw, fh, fin === 'flat' ? 30 : 14); g.clip(); g.drawImage(im, fx + (fw - im.width * sc) / 2, fy + (fh - im.height * sc) / 2, im.width * sc, im.height * sc); g.restore();
      g.lineWidth = 6; g.strokeStyle = '#0e0f12'; g.beginPath(); g.roundRect(fx, fy, fw, fh, fin === 'flat' ? 30 : 14); g.stroke();
      g.textAlign = 'center'; g.textBaseline = 'middle'; const ly = h / 2 - (h - 18 - fh) / 2 - 6, s = fit(g, it.label, w * .86, h * .15, 30, 900, fin === 'anime');
      if (fin === 'anime' || fin === 'holo') { g.lineJoin = 'round'; g.lineWidth = s * .22; g.strokeStyle = '#0e0f12'; g.strokeText(it.label, 0, ly); g.fillStyle = '#fff'; }
      else if (fin === 'linocut') { g.fillStyle = '#ff5a1f'; g.globalCompositeOperation = 'multiply'; g.fillText(it.label, 4, ly + 3); g.globalCompositeOperation = 'source-over'; g.fillStyle = '#0e0f12'; }
      else g.fillStyle = ink;
      g.fillText(it.label, 0, ly); return;
    }
    const gc = { ink: fin === 'linocut' ? '#0e0f12' : ink, fg: DARK.has(it.color) ? shade(PAL[it.color], 1.5) : '#fffaf0',
      accent: fin === 'linocut' ? '#ff5a1f' : DARK.has(it.color) ? PAL.mustard : (it.color === 'orange' ? '#0e0f12' : '#c1331b') };
    if (it.id === 'n16' || hook) { // big number
      g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, it.label, w * .8, h * .62, 60, 900, fin === 'anime'); g.fillStyle = ink;
      if (fin === 'anime' || fin === 'holo') { g.lineWidth = 14; g.strokeStyle = '#0e0f12'; g.lineJoin = 'round'; g.strokeText(it.label, 0, -h * .06); g.fillStyle = '#fff'; }
      g.fillText(it.label, 0, -h * .06);
      g.font = FONT(900, h * .17, fin === 'anime'); g.fillStyle = gc.accent === '#0e0f12' ? ink : gc.accent; g.fillText(it.sub.toUpperCase(), 0, h * .33); return;
    }
    const gs = it.sub ? h * .48 : h * .56, gy = it.sub ? -h * .22 : -h * .12;
    g.save(); g.translate(0, gy); (FK.glyphs[it.glyph] || (() => {}))(g, gs, gc, 0); g.restore();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    const ly = it.sub ? h * .2 : h * .31, s = fit(g, it.label, w * .86, it.id === 'filmkit' ? h * .3 : h * .2, 34, 900, fin === 'anime');
    if (fin === 'anime' || fin === 'holo') { g.lineJoin = 'round'; g.lineWidth = s * .22; g.strokeStyle = '#0e0f12'; g.strokeText(it.label, 0, ly); g.fillStyle = '#fff'; }
    else if (fin === 'linocut') { g.fillStyle = '#ff5a1f'; g.globalCompositeOperation = 'multiply'; g.fillText(it.label, 5, ly + 4); g.globalCompositeOperation = 'source-over'; g.fillStyle = '#0e0f12'; }
    else g.fillStyle = ink;
    g.fillText(it.label, 0, ly);
    if (it.sub) { fit(g, it.sub, w * .84, h * .09, 18, 800, false); g.fillStyle = ink; g.globalAlpha = .85; g.fillText(it.sub, 0, h * .365); g.globalAlpha = 1; }
  };
  const decor = (g, fin, it, w, h, col) => { // body shading, drawn clipped to the body
    const dark = DARK.has(it.color);
    if (fin === 'glossy') {
      let q = g.createLinearGradient(0, -h / 2, 0, h / 2); q.addColorStop(0, 'rgba(255,255,255,.26)'); q.addColorStop(.5, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(0,0,0,.28)');
      g.fillStyle = q; g.fillRect(-w / 2, -h / 2, w, h);
      g.fillStyle = 'rgba(255,255,255,.42)'; g.beginPath(); g.ellipse(-w * .12, -h * .62, w * .62, h * .36, -.08, 0, TAU); g.fill();
      g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 4; g.beginPath(); g.roundRect(-w / 2 + 10, -h / 2 + 10, w - 20, h - 20, 44); g.stroke();
    } else if (fin === 'anime') {
      g.fillStyle = shade(col, dark ? 1.35 : .78); g.beginPath(); g.moveTo(w * .1, h / 2); g.lineTo(w / 2, -h * .1); g.lineTo(w / 2, h / 2); g.closePath(); g.fill(); // cel shadow
      g.fillStyle = 'rgba(0,0,0,.22)'; for (let y = -h / 2; y < h / 2; y += 18) for (let x = -w / 2; x < w / 2; x += 18) { // halftone in the shadow
        const d = (x * .75 + y * .66) / (w * .75) - .15; if (d > 0) { g.beginPath(); g.arc(x + (y / 18 % 2) * 9, y, 1.2 + 4 * Math.min(1, d), 0, TAU); g.fill(); } }
      g.save(); g.globalAlpha = .13; g.fillStyle = '#fff'; for (let i = 0; i < 28; i++) { const a = i / 28 * TAU; g.beginPath(); g.moveTo(0, 0);
        g.arc(0, 0, w, a, a + .06); g.closePath(); g.fill(); } g.restore(); // speed lines
    } else if (fin === 'holo') {
      g.strokeStyle = 'rgba(255,255,255,.07)'; g.lineWidth = 2; for (let x = -w - h; x < w; x += 12) { g.beginPath(); g.moveTo(x, h / 2); g.lineTo(x + h, -h / 2); g.stroke(); }
    } else if (fin === 'flat') {
      g.fillStyle = shade(col, dark ? 1.3 : .86); g.beginPath(); g.arc(w * .42, h * .5, h * .62, 0, TAU); g.fill();
    } else if (fin === 'linocut') {
      grain(g, w, h, it.t * 7 + 3, .35); g.strokeStyle = 'rgba(14,15,18,.5)'; g.lineWidth = 3;
      for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(-w / 2 + i * 13, -h / 2); g.lineTo(-w / 2, -h / 2 + i * 13); g.stroke(); g.beginPath(); g.moveTo(w / 2 - i * 13, h / 2); g.lineTo(w / 2, h / 2 - i * 13); g.stroke(); }
    }
  };
  const BORDER = { glossy: ['#f7f4ec', 20], anime: ['#ffffff', 16], holo: ['#e8edf2', 18], flat: ['#efe9dc', 22], linocut: ['#f3ecda', 24] };
  FK.sticker = {
    build(it) { // -> { base, sil, w, h, cx, cy } ; base is K x the world size
      const fin = it.finish, [bc, bw] = BORDER[fin], out = fin === 'anime' ? 9 : 0, art = it.art && FK.A[it.art];
      const w = it.w, h = it.h, W = Math.ceil((w + 2 * (bw + out + PAD)) * K), H = Math.ceil((h + 2 * (bw + out + PAD)) * K);
      const base = FK.mk(W, H), g = base.getContext('2d'); g.translate(W / 2, H / 2); g.scale(K, K);
      const col = PAL[it.color];
      if (art) { // a mug art sticker: the picture already has its die-cut border; the finish decorates its silhouette
        const ar = art.el, s = Math.min(w / ar.width, h / ar.height) * (it.art_scale || 1), aw = ar.width * s, ah = ar.height * s;
        const sil = FK.mk(W, H), sg = sil.getContext('2d'); sg.translate(W / 2, H / 2); sg.scale(K, K); sg.drawImage(ar, -aw / 2, -ah / 2, aw, ah);
        sg.globalCompositeOperation = 'source-in'; sg.setTransform(1, 0, 0, 1, 0, 0); sg.fillStyle = '#000'; sg.fillRect(0, 0, W, H);
        g.setTransform(1, 0, 0, 1, 0, 0);
        if (fin === 'anime') for (let i = 0; i < 16; i++) g.drawImage(sil, Math.cos(i / 16 * TAU) * 9 * K, Math.sin(i / 16 * TAU) * 9 * K);
        g.setTransform(K, 0, 0, K, W / 2, H / 2); g.drawImage(ar, -aw / 2, -ah / 2, aw, ah);
        g.save(); g.globalCompositeOperation = 'source-atop'; g.setTransform(1, 0, 0, 1, 0, 0);
        if (fin === 'glossy') { const q = g.createLinearGradient(0, 0, 0, H); q.addColorStop(0, 'rgba(255,255,255,.35)'); q.addColorStop(.45, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(0,0,0,.18)'); g.fillStyle = q; g.fillRect(0, 0, W, H); }
        if (fin === 'linocut') { g.globalAlpha = .3; g.fillStyle = '#0e0f12'; for (let y = 0; y < H; y += 14) for (let x = (y / 14 % 2) * 7; x < W; x += 14) { g.beginPath(); g.arc(x, y, 2.2, 0, TAU); g.fill(); } }
        if (fin === 'anime') { g.globalAlpha = .14; g.fillStyle = '#000'; for (let y = 0; y < H; y += 20) for (let x = (y / 20 % 2) * 10; x < W; x += 20) { g.beginPath(); g.arc(x, y, 3, 0, TAU); g.fill(); } }
        g.restore(); g.setTransform(K, 0, 0, K, W / 2, H / 2);
        const lab = it.label, ly = ah / 2 - 18; g.textAlign = 'center'; g.textBaseline = 'middle'; const s2 = fit(g, lab, aw * 1.1, 60, 30, 900, fin === 'anime');
        const tw = g.measureText(lab).width + 44; g.save(); g.translate(0, ly); g.rotate(-.035);
        g.fillStyle = fin === 'linocut' ? '#f3ecda' : fin === 'holo' ? '#0e0f12' : fin === 'anime' ? '#f2c230' : '#fffaf0';
        g.strokeStyle = '#0e0f12'; g.lineWidth = fin === 'anime' ? 6 : 0; g.beginPath(); g.roundRect(-tw / 2, -s2 * .75, tw, s2 * 1.5, 12); g.fill(); if (fin === 'anime') g.stroke();
        g.fillStyle = fin === 'holo' ? '#efe9dc' : '#0e0f12'; g.fillText(lab, 0, 2); g.restore();
        return { base, sil, w: W / K, h: H / K, it, art: true };
      }
      shapeOf(g, fin, w, h, it.t * 5 + 1); // border = fat stroke of the same path, then the body
      if (out) { g.lineJoin = 'round'; g.lineWidth = 2 * (bw + out); g.strokeStyle = '#0e0f12'; g.stroke(); }
      g.lineJoin = 'round'; g.lineWidth = 2 * bw; g.strokeStyle = bc; g.stroke(); g.fillStyle = bc; g.fill();
      g.save(); shapeOf(g, fin, w, h, it.t * 5 + 1); g.clip();
      g.fillStyle = fin === 'linocut' ? '#ece3cf' : fin === 'holo' ? '#0e0f12' : col; g.fillRect(-w / 2, -h / 2, w, h);
      if (fin === 'linocut' && it.color !== 'bone' && it.color !== 'chalk') { g.fillStyle = col; g.globalAlpha = .9; g.fillRect(-w / 2, -h / 2, w, h * .2); g.globalAlpha = 1; }
      decor(g, fin, it, w, h, col); label(g, it, fin, w, h, col); g.restore();
      const sil = FK.mk(W, H), sg = sil.getContext('2d'); sg.drawImage(base, 0, 0); sg.globalCompositeOperation = 'source-in'; sg.fillStyle = '#000'; sg.fillRect(0, 0, W, H);
      return { base, sil, w: W / K, h: H / K, it };
    },
    scratch: null,
    draw(g, st, T, o = {}) { // o: { dim 0..1, zoom, glintAt }
      const it = st.it, u = T - it.t; if (u < 0) return;
      const fly = .12, k = FK.ease.out3(Math.min(1, u / fly)), v = Math.max(0, u - fly), q = u > fly ? Math.exp(-v * 13) * Math.cos(v * 38) * .09 : 0;
      const sc = (2.1 - 1.1 * k), rot = it.rot * Math.PI / 180 + (1 - k) * .4 * (it.idx % 2 ? 1 : -1) + (it.finish === 'linocut' ? (Math.floor(T * 12) % 2 - .5) * .012 : 0);
      const lift = 1 - k, hard = it.finish === 'flat';
      g.save(); g.translate(it.x, it.y); g.rotate(rot); g.scale(sc * (1 + q), sc * (1 - q)); g.globalAlpha = Math.min(1, u / .04);
      if (it.finish === 'anime' && u < .3 && u > .08) { const e = (u - .08) / .22, r0 = st.w * (.42 + .5 * e), r1 = r0 + st.w * .22 * (1 - e); // impact lines
        g.save(); g.strokeStyle = `rgba(255,255,255,${.9 * (1 - e)})`; g.lineWidth = 7 * (1 - e) + 2; g.lineCap = 'round'; for (let i = 0; i < 16; i++) { const a = i / 16 * TAU + it.idx;
          g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0 * .7); g.lineTo(Math.cos(a) * r1, Math.sin(a) * r1 * .7); g.stroke(); } g.restore(); }
      g.shadowColor = `rgba(0,0,0,${hard ? .6 : .5 - .2 * lift})`; g.shadowBlur = hard ? 0 : 26 + 50 * lift; g.shadowOffsetX = hard ? 16 : 6 + 26 * lift; g.shadowOffsetY = hard ? 16 : 14 + 40 * lift;
      g.drawImage(st.base, -st.w / 2, -st.h / 2, st.w, st.h); g.shadowColor = 'transparent';
      const fx = this.fx(st, T, u);
      if (fx) g.drawImage(fx, -st.w / 2, -st.h / 2, st.w, st.h);
      if (o.dim > .01) { g.globalAlpha = o.dim; g.drawImage(st.sil, -st.w / 2, -st.h / 2, st.w, st.h); }
      g.restore();
    },
    fx(st, T, u) { // moving highlight clipped to the sticker alpha; null when nothing to draw this frame
      const it = st.it, fin = it.finish, W = st.base.width, H = st.base.height;
      let on = false, ph = 0;
      if (fin === 'glossy') { ph = ((T - it.t - .15 + it.idx * .31) % 2.4 + 2.4) % 2.4 / .7; on = ph < 1 && u > .1; }
      if (fin === 'holo') on = true;
      if (fin === 'anime') { ph = ((T - it.t + it.idx * .17) % 1.6) / 1.6; on = ph < .35 && u > .1 && !st.art; ph /= .35; }
      if (!on) return null;
      const S = this.scratch || (this.scratch = FK.mk(1, 1)); if (S.width !== W || S.height !== H) { S.width = W; S.height = H; }
      const g = S.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, W, H); g.drawImage(st.base, 0, 0);
      g.globalCompositeOperation = 'source-atop';
      if (fin === 'holo') {
        const a = T * 70 + it.idx * 30, q = g.createLinearGradient(0, 0, W, H * .7), sh = (T * .35 + it.idx * .13) % 1;
        for (let i = 0; i <= 6; i++) q.addColorStop(i / 6, `hsla(${(a + i * 60) % 360},95%,62%,${it.swatch ? .14 : st.art ? .28 : .5})`);
        g.fillStyle = q; g.globalAlpha = 1; g.fillRect(0, 0, W, H);
        g.globalCompositeOperation = 'lighter'; const x = (sh * 2.4 - .7) * W; const b = g.createLinearGradient(x - 90, 0, x + 90, 0);
        b.addColorStop(0, 'rgba(255,255,255,0)'); b.addColorStop(.5, 'rgba(255,255,255,.45)'); b.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = b; g.fillRect(0, 0, W, H);
        g.globalCompositeOperation = 'destination-in'; g.drawImage(st.base, 0, 0);   // the additive band must not spill past the sticker
      } else { // a diagonal white glint band crossing the sticker (glossy), or a short bright flash band (anime)
        const x = (ph * 1.8 - .4) * W, b = g.createLinearGradient(x - 70, 0, x + 70, 0);
        g.setTransform(1, 0, -.25, 1, W * .12, 0);
        const a = fin === 'glossy' ? .6 : .35; b.addColorStop(0, 'rgba(255,255,255,0)'); b.addColorStop(.5, `rgba(255,255,255,${a})`); b.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = b; g.fillRect(-W, 0, 3 * W, H);
      }
      return S;
    },
  };
})();
