// Shot I_d: the film's own frame (girl, fox, lantern) converted live to glyphs, rain-built, scanned to dots, then zoomed into the dot lantern.
(() => {
  const W = FK.W, H = FK.H, TAU = Math.PI * 2, KIT = FK.ascii('art/gf.map.txt');
  const SL = [421, 684], K0 = 1080 / 856, RAMP = ' .,:;=+*#%@';
  const s2 = FK.mk(2, 2), g2 = s2.getContext('2d', { willReadFrequently: true });
  const sc = FK.mk(2, 2), sg = sc.getContext('2d', { willReadFrequently: true });
  const lay = FK.mk(W, H), lg = lay.getContext('2d'), kl = FK.mk(W, H), kg = kl.getContext('2d');
  const bl = FK.mk(W / 6, H / 6), bg = bl.getContext('2d');
  const hash = (a, b, c = 0) => { let h = (a * 374761393 + b * 668265263 + c * 2147483647) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
  const sm = (a, b, x) => { const u = FK.clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
  const amber = L => { // dark amber -> amber -> pale gold
    const a = [110, 50, 12], b = [255, 150, 30], c = [255, 238, 175];
    const m = L < .6 ? L / .6 : (L - .6) / .4, p = L < .6 ? [a, b] : [b, c];
    return p[0].map((v, i) => Math.round(v + (p[1][i] - v) * m));
  };
  FK.shot({ id: 'asc', assets: ['src', 'icl'], draw(g, t) {
    const src = FK.A.src.el, icl = FK.A.icl.el;
    // camera: slow drift over the picture, then a push onto the lantern
    const zq = FK.ease.inOut(FK.clamp((t - 1.75) / 1.1));
    const Z = Math.exp(Math.log(1.04) * FK.clamp(t / 1.75) + Math.log(7.2 / 1.04) * zq);
    const F = [FK.lerp(428, SL[0], zq), FK.lerp(536, SL[1], zq)], A = [W / 2, FK.lerp(H / 2, 700, zq)], s = K0 * Z;
    const q = FK.clamp((t - 1.75) / 1.1), qq = FK.ease.inOut(q);
    const CW = FK.lerp(10, 21, qq), CH = FK.lerp(18, 37.7, qq), ox = FK.lerp(0, -6.5, qq), oy = FK.lerp(0, -3.85, qq);
    const cols = Math.ceil((W - ox) / CW) + 1, rows = Math.ceil((H - oy) / CH) + 1;
    sc.width = cols; sc.height = rows; sg.imageSmoothingQuality = 'high';
    sg.setTransform(s / CW, 0, 0, s / CH, (A[0] - s * F[0] - ox) / CW, (A[1] - s * F[1] - oy) / CH);
    sg.drawImage(src, 0, 0);
    const px = sg.getImageData(0, 0, cols, rows).data;
    s2.width = cols; s2.height = rows; g2.imageSmoothingQuality = 'high'; g2.setTransform(1 / CW, 0, 0, 1 / CH, -ox / CW, -oy / CH); g2.drawImage(icl, 0, 0, W, H);
    const p2 = g2.getImageData(0, 0, cols, rows).data, mm = sm(.35, 1, qq);
    // background: dark warm, never black; fades to black as the dot lantern lands
    g.fillStyle = 'rgb(0,0,0)'; g.fillRect(0, 0, W, H);
    const bgA = 1 - sm(2.3, 2.9, t), gr = g.createRadialGradient(W / 2, H * .5, 0, W / 2, H * .5, H * .8);
    gr.addColorStop(0, `rgba(70,32,12,${.55 * bgA})`); gr.addColorStop(1, `rgba(24,12,8,${.55 * bgA})`); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    lg.clearRect(0, 0, W, H); lg.textAlign = 'center'; lg.textBaseline = 'middle';
    lg.font = `bold ${Math.round(CH * .9)}px "DejaVu Sans Mono", monospace`;
    const scan = FK.lerp(-80, W + 80, FK.ease.inOut(FK.clamp((t - 1.0) / .9)));
    const rainT = t * 1;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const i = (r * cols + c) * 4, cx = ox + (c + .5) * CW, cy = oy + (r + .5) * CH;
      let L = (.2126 * px[i] + .7152 * px[i + 1] + .0722 * px[i + 2]) / 255;
      const sx = F[0] + (cx - A[0]) / s, sy = F[1] + (cy - A[1]) / s;           // source px under this cell
      const d = Math.hypot((sx - SL[0]) / 58, (sy - SL[1]) / 80), lw = sm(1.12, .92, d);
      L = Math.pow(FK.clamp((L - .04) / .7), .6) * .85; const Lr = L;                 // density follows luminance
      L = Math.max(L, .1 * (1 - qq));
      L = FK.lerp(L, Math.min(1, .3 + Lr * 1.05), lw);                               // the lantern is the brightest thing
      const keep = 1 - qq * (1 - lw);                                // the world drains, the lantern stays
      L *= keep;
      { const a2 = (p2[i] * .2126 + p2[i + 1] * .7152 + p2[i + 2] * .0722) / 255; L = FK.lerp(L, Math.pow(FK.clamp(a2 / .3), .8), mm); }
      let alpha = 1, ch, head = 0;
      if (t < 1.25) {                                                               // character rain paints the picture top-down
        const dl = hash(c, 7) * .6 - .3, hr = (t - dl) * 115, since = hr - r;
        if (lw < .35) {
          if (since < 0) { L = .13 + .05 * hash(c, r, 3); ch = '.'; }
          else if (since < 9) { head = 1 - since / 9; ch = RAMP[1 + ((hash(c, r, Math.floor(t * 14)) * 10) | 0)]; L = Math.max(L, .35 + .65 * head); }
        }
      }
      let k = Math.min(RAMP.length - 1, Math.floor(L * RAMP.length));
      if (L > .12 && L < .85 && hash(c, r, Math.floor(t * 8)) < .22) k = Math.max(1, Math.min(RAMP.length - 1, k + (hash(r, c, Math.floor(t * 8) + 5) < .5 ? -1 : 1)));
      ch = ch || RAMP[k]; if (ch === ' ') ch = '.';
      let col = amber(head > .9 ? 1 : Math.min(1, L * 1.05 + .08)); if (mm > 0) col = col.map((v, j) => Math.round(FK.lerp(v, [255, 140, 4][j], mm)));
      if (L < .02) continue;
      const dotMode = cx < scan - 60 || t > 1.9;
      if (dotMode || t > 1.9) { const rad = CW * (.1 + .33 * Math.min(1, L * 1.1)); if (L < .03) continue;
        lg.fillStyle = `rgb(${col})`; lg.beginPath(); lg.arc(cx, cy, rad, 0, TAU); lg.fill(); }
      else { lg.fillStyle = `rgb(${col})`; lg.globalAlpha = alpha; lg.fillText(ch, cx, cy); lg.globalAlpha = 1; }
    }
    g.drawImage(lay, 0, 0);
    // the kit's own dot portrait of the same frame, behind the scan line
    if (t > 1.0 && t < 2.3) {
      kg.clearRect(0, 0, W, H); const z = 1.0 + .04 * FK.clamp(t / 1.75);
      kg.save(); kg.translate(W / 2, H / 2); kg.scale(z, z); kg.translate(-W / 2, -H / 2);
      KIT.draw(kg, t, { u: 1, loop: 4, x: 0, y: 0, w: W, h: H * 1.0 }); kg.restore();
      kg.globalCompositeOperation = 'source-atop'; const tg = kg.createLinearGradient(0, 0, 0, H); tg.addColorStop(0, '#ffc060'); tg.addColorStop(1, '#ff8a2a'); kg.fillStyle = tg; kg.fillRect(0, 0, W, H); kg.globalCompositeOperation = 'source-over';
      g.save(); g.beginPath(); g.rect(0, 0, Math.max(0, t > 1.9 ? W : scan - 60), H); g.clip(); g.globalAlpha = 1 - sm(1.95, 2.3, t); g.drawImage(kl, 0, 0); g.restore();
      // the scan line itself
      const sx0 = scan - 60, ga = g.createLinearGradient(sx0 - 40, 0, sx0 + 40, 0); ga.addColorStop(0, 'rgba(255,200,120,0)'); ga.addColorStop(.5, 'rgba(255,225,170,.55)'); ga.addColorStop(1, 'rgba(255,200,120,0)');
      g.fillStyle = ga; g.fillRect(sx0 - 40, 0, 80, H);
    }
    // bloom
    bg.clearRect(0, 0, bl.width, bl.height); bg.drawImage(g.canvas, 0, 0, bl.width, bl.height);
    g.save(); g.globalCompositeOperation = 'lighter'; g.filter = 'blur(14px) brightness(1.25)'; g.globalAlpha = .75; g.drawImage(bl, 0, 0, W, H); g.restore();
    // land on the I_c last frame
    const land = sm(2.78, 2.96, t); if (land > 0) { g.save(); g.globalAlpha = land; g.drawImage(icl, 0, 0, W, H); g.restore(); }
    if (t > 2.95) g.drawImage(icl, 0, 0, W, H);
  } });
})();
