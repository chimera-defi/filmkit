// filmkit fold: a flat card folds shut and a cycle sprite (a bird, a toy) springs out of it. Pure in u 0..1.
// bakeCycle(srcId, newId, fn(ctx, frameIndex, w, h)): derived cycle = the source frames with fn's decal drawn on each
// (a seal, a patch of colour), built lazily once at the first call (source loaded). Returns newId.
(() => {
  const FK = window.FK, own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
  FK.bakeCycle = (srcId, newId, fn) => {
    const s = own(FK.A, srcId) ? FK.A[srcId] : null;
    if (own(FK.A, newId)) return newId;
    if (!s || !s.frames) throw new Error('bakeCycle: cycle not loaded: ' + srcId + ' (add it to the shot assets)');
    const frames = s.frames.map((f, i) => {
      const w = f.naturalWidth || f.width, h = f.naturalHeight || f.height, c = FK.mk(w, h), x = c.getContext('2d');
      x.drawImage(f, 0, 0); fn(x, i, w, h);
      // sprite() reads naturalWidth / naturalHeight
      return Object.defineProperties(c, { naturalWidth: { value: w }, naturalHeight: { value: h } });
    });
    Object.defineProperty(FK.A, newId, { value: { m: { ...s.m }, frames }, enumerable: true, configurable: true, writable: true });
    return newId;
  };
  // o: src (card canvas/image), k (screen px per src px), cycle (sprite id), bs (sprite scale), flip, by (sprite feet
  // below the card centre), feet (px the sprite anchor sits above its feet), sh (shade of halves, crease dark, crease
  // light as 'r,g,b'), sha/shc (contact shadow), step (squash poses held on 4 steps), t (flap: the cycle runs at 12 fps once folded)
  FK.fold = (g, x, y, u, o) => {
    const { src, k: rawK = 1, bs: rawBs = 0.8, sh = ['80,70,60', '170,165,155', '40,36,32', '240,238,232'] } = o;
    const k = Number.isFinite(rawK) && rawK >= 0 ? rawK : 1;
    const bs = Number.isFinite(rawBs) ? rawBs : 0.8;
    u = typeof u !== 'number' || Number.isNaN(u) ? 0 : FK.clamp(u);
    const w = src.width || src.naturalWidth, h = src.height || src.naturalHeight, E = FK.ease;
    const close = FK.clamp(u / 0.55), pop = FK.clamp((u - 0.55) / 0.15), a = E.inOut(close) * 1.3;
    const ca = Math.cos(a), sa = Math.sin(a);
    FK.shadow(g, x, y + 10 * k, w * k * (0.9 * ca + 0.25), 60 * k * (1 - 0.3 * sa),
      { a: Number.isFinite(o.sha) ? o.sha : 0.35, c: o.shc || '#2a1608' });
    if (pop < 1) { // both halves hinge up about the centre crease; the whole thing squats then lifts
      const lift = sa * h * k * 0.06, line = (c, lw, x0, y0, y1) => {
        g.strokeStyle = `rgba(${c})`; g.lineWidth = lw; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0, y1); g.stroke();
      };
      g.save(); g.globalAlpha = 1 - E.in(pop);
      for (const sg of [-1, 1]) {
        g.save(); g.translate(x, y - lift); g.transform(ca * k, -sg * 0.5 * sa * k, 0, k * (1 - 0.22 * sa), 0, 0);
        g.beginPath(); g.rect(sg < 0 ? -w / 2 : 0, -h / 2, w / 2, h); g.clip(); g.drawImage(src, -w / 2, -h / 2);
        g.globalCompositeOperation = 'multiply';
        g.fillStyle = sg < 0 ? `rgba(${sh[0]},${0.28 * sa})` : `rgba(${sh[1]},${0.12 * sa})`;
        g.fillRect(sg < 0 ? -w / 2 : 0, -h / 2, w / 2, h); g.restore();
      }
      g.save(); g.translate(x, y - lift); g.globalAlpha *= Math.min(1, close * 1.6); g.lineCap = 'round';
      const L = h * k * (0.4 - 0.1 * sa);
      line(sh[2] + ',.8', 2.4, 0, -L, L); line(sh[3] + ',.7', 1.3, 2, -h * k * 0.3, h * k * 0.3);
      g.restore(); g.restore();
    }
    if (pop > 0) { // the sprite springs out: squash and stretch about its feet, then settles
      const d = u - 0.7, e = 1 + 0.06 * Math.exp(-d * 22) * Math.cos(d * 70);
      // squash keys end where the settle curve starts, so nothing pops at u = 0.7
      const SQ = [[0, [0.4, 0.5]], [0.33, [0.85, 1.2]], [0.67, [1.28, 0.85]], [1, [1.06, 1 / 1.06]]];
      const SQ4 = SQ.map(q => q[1]); // o.step: the same poses held on 4 steps (on twos feel)
      const st = u >= 0.7 ? [e, 1 / e] : o.step ? SQ4[Math.min(3, Math.floor(pop * 4))] : FK.keys(SQ, pop);
      const n = (FK.A[o.cycle].frames || []).length || 1, tf = typeof o.t === 'number' ? o.t * 12 : NaN;
      const fr = u >= 1 && Number.isFinite(tf) ? ((Math.floor(tf) % n) + n) % n : 0;
      const by = Number.isFinite(o.by) ? o.by : 8 * k, feet = Number.isFinite(o.feet) ? o.feet : 0;
      FK.sprite(g, o.cycle, x, y + by - feet * st[1],
        { sx: bs * st[0], sy: bs * st[1], flip: !!o.flip, frame: fr, a: FK.clamp(pop * 2.2) });
    }
  };
})();
