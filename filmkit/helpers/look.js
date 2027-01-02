// filmkit look: form shadow on sprites, horizon haze, light shafts, dappled shade. Pure in t; light presets are data.
(() => {
  const FK = window.FK, rgba = (c, a) => `rgba(${FK.rgb(c)},${a})`, cache = new Map();
  const opt = o => (o && typeof o === 'object' ? o : {});
  const num = (v, d) => (Number.isFinite(v) ? v : d);
  const col = (v, d) => (typeof v === 'string' && v) || (Array.isArray(v) && v.length >= 3 && v.slice(0, 3).every(Number.isFinite)) ? v : d;
  FK.LIGHT = { // light = direction toward the light; k = shadow width in px at scale 1
    day: { light: [-1, -0.7], c: '#5a5aa0', a: 0.42, k: 22 }, dusk: { light: [-1, -0.2], c: '#5a3a80', a: 0.42, k: 22 },
    dawn: { light: [1, -0.2], c: '#7a5a8a', a: 0.4, k: 22 },
  };
  const form = (key, el, [dx, dy], k, c, a) => { // alpha minus alpha shifted k px toward the light, softened, tinted
    const kk = [key, dx, dy, k, c, a].join('|');
    const w = el && (el.naturalWidth || el.width), h = el && (el.naturalHeight || el.height);
    if (!(w > 0) || !(h > 0) || !Number.isFinite(w) || !Number.isFinite(h)) return null;
    if (!cache.has(kk)) {
      const r = FK.mk(w, h), x = r.getContext('2d');
      x.drawImage(el, 0, 0); x.globalCompositeOperation = 'destination-out';
      x.filter = 'blur(2px)'; x.drawImage(el, dx * k, dy * k); x.filter = 'none';   // built once per key, then cached
      x.globalCompositeOperation = 'source-in'; x.fillStyle = rgba(c, a); x.fillRect(0, 0, w, h);
      x.globalCompositeOperation = 'destination-in'; x.drawImage(el, 0, 0); // never outside the sprite
      cache.set(kk, r);
    }
    return cache.get(kk);
  };
  // Multiply form shadow clipped to `el`'s alpha; shared by FK.formShade (sprite) and FK.rig.cut
  FK.formOverlay = (g, key, el, x, y, ax, ay, so = {}, lt = FK.LIGHT.day) => {
    so = opt(so); lt = opt(lt);
    const def = FK.LIGHT.day, light = Array.isArray(lt.light) && lt.light.length >= 2 && lt.light.slice(0, 2).every(Number.isFinite) ? lt.light : def.light;
    const a = Number.isFinite(so.a) ? so.a : 1, rot = Number.isFinite(so.rot) ? so.rot : 0;
    const sx = Number.isFinite(so.sx) ? so.sx : Number.isFinite(so.s) ? so.s : 1;
    const sy = Number.isFinite(so.sy) ? so.sy : Number.isFinite(so.s) ? so.s : 1;
    const blur = Number.isFinite(so.blur) && so.blur > 0.3 ? so.blur : 0;
    if (so.op || a < 0.05) return;
    const q = Math.round(rot * 5) / 5, co = Math.cos(-q), si = Math.sin(-q);
    const [wx, wy] = light;
    let [lx, ly] = [wx * co - wy * si, wx * si + wy * co]; // world light -> sprite space
    if ((so.flip ? -1 : 1) * sx < 0) lx = -lx;
    if (sy < 0) ly = -ly;
    const n = Math.hypot(lx, ly) || 1, kw = Math.min(1.5, 1 / Math.max(0.3, Math.abs(sx)));
    const k = Math.max(3, Math.round((Number.isFinite(lt.k) ? lt.k : def.k) * kw));
    const sh = form(key, el, [Math.round(lx / n * 10) / 10, Math.round(ly / n * 10) / 10], k, typeof lt.c === 'string' && lt.c ? lt.c : def.c, Number.isFinite(lt.a) ? lt.a : def.a);
    if (!sh) return;
    g.save(); FK.place(g, x, y, { ...so, rot, sx, sy }); if (blur) g.filter = `blur(${blur}px)`;
    g.globalCompositeOperation = 'multiply'; g.globalAlpha = a; g.drawImage(sh, -ax, -ay); g.restore();
  };
  // FK.sprite + a multiply form shadow clipped to its alpha; lt = {light: [lx, ly] (toward the light), c, a, k px}
  FK.formShade = (g, id, x, y, so = {}, lt = FK.LIGHT.day) => {
    so = opt(so);
    const r = FK.sprite(g, id, x, y, so), A = FK.A[id], f = so.frame || 0, el = A.frames ? A.frames[f] : A.el;
    FK.formOverlay(g, id + '#' + f, el, x, y, r.ax, r.ay, so, lt);
    return r;
  };
  // any FK.sprite call (and helpers that draw through it: FK.bird, FK.cycle) takes `form: FK.LIGHT.day` (or any light) for the same shadow
  const plain = FK.sprite;
  FK.sprite = (g, id, x, y, o = {}) => { o = opt(o); return o.form ? FK.formShade(g, id, x, y, { ...o, form: null }, o.form) : plain(g, id, x, y, o); };
  FK.haze = (g, o = {}) => { // band of screen light around y; pass t to breathe slowly
    o = opt(o);
    const { y, h } = o, c = col(o.c, '#e4eef6'), a = num(o.a, 0.12), t = Number.isFinite(o.t) ? o.t : null;
    if (!Number.isFinite(y) || !Number.isFinite(h)) return;
    const gr = g.createLinearGradient(0, y - h, 0, y + h * 0.7);
    for (const [p, m] of [[0, 0], [0.3, 0.3], [0.62, 1], [0.85, 0.3], [1, 0]]) gr.addColorStop(p, rgba(c, m));
    g.save(); g.globalCompositeOperation = 'screen';
    g.globalAlpha = a * (t == null ? 1 : 1 + 0.12 * Math.sin(t * 0.5 + 1));
    g.fillStyle = gr; g.fillRect(0, y - h, FK.W, h * 1.7); g.restore();
  };
  FK.shafts = (g, t, o = {}) => { // n faint wide diagonal shafts drifting slowly inside rect; angle = lean (rad)
    o = opt(o);
    const { n = 2, seed = 0 } = o, angle = num(o.angle, 0.5), c = col(o.c, '#fff4d4'), a = num(o.a, 0.055), T = num(t, 0);
    const rect = Array.isArray(o.rect) && o.rect.length >= 4 && o.rect.slice(0, 4).every(Number.isFinite) ? o.rect : [0, 0, FK.W, FK.H];
    const count = Number.isFinite(n) ? Math.max(0, Math.min(64, Math.floor(n))) : 2; // a non-finite or huge n must not spin the frame forever
    const [rx, ry, rw, rh] = rect;
    g.save(); g.beginPath(); g.rect(...rect); g.clip(); g.globalCompositeOperation = 'screen';
    for (let i = 0; i < count; i++) {
      const cx = rx + (rw * (i + 0.5)) / count + 60 * Math.sin(T * 0.22 + i * 2.1) + 120 * FK.noise(i * 3.1, 7, seed);
      const w = rw * (0.08 + 0.06 * FK.hash(i, seed + 4)), al = a * (0.75 + 0.25 * Math.sin(T * 0.35 + i * 1.7));
      const gr = g.createLinearGradient(cx - w, 0, cx + w, 0);
      for (const [p, m] of [[0, 0], [0.3, 0.5], [0.5, 1], [0.72, 0.5], [1, 0]]) gr.addColorStop(p, rgba(c, al * m));
      g.save(); g.translate(cx, ry); g.transform(1, 0, -Math.tan(angle), 1, 0, 0); g.translate(-cx, -ry);
      g.fillStyle = gr; g.fillRect(cx - w - 20, ry, 2 * w + 40, rh); g.restore();
    }
    g.restore();
  };
  let blot, layer, layerKey = ''; // dapple: soft blotches drifting inside rect [x, y, w, h]; clip a polygon first for any other shape
  FK.dapple = (g, t, rect, o = {}) => {
    if (!Array.isArray(rect) || rect.length < 4 || !rect.slice(0, 4).every(Number.isFinite)) return;
    const oo = opt(o), seed = num(oo.seed, 0), a = num(oo.a, 0.22), c = col(oo.c, '#4a4a8c'), sz = oo.sz ?? 90;
    const [x0, y0, w, h] = rect, s = seed * 100, T = num(t, 0);
    if (!(w > 0) || !(h > 0) || !Number.isFinite(sz) || sz <= 0) return;
    if (!blot) {
      blot = FK.mk(128, 128); const r = blot.getContext('2d').createRadialGradient(64, 64, 0, 64, 64, 64);
      r.addColorStop(0, '#fff'); r.addColorStop(0.5, 'rgba(255,255,255,.6)'); r.addColorStop(1, 'rgba(255,255,255,0)');
      blot.getContext('2d').fillStyle = r; blot.getContext('2d').fillRect(0, 0, 128, 128);
    }
    const key = w + 'x' + h; // one scratch layer, resized when the rect changes, is fully redrawn each call
    if (!layer) layer = FK.mk(w, h);
    if (layerKey !== key) { layer.width = w; layer.height = h; layerKey = key; }
    const lg = layer.getContext('2d');
    lg.globalCompositeOperation = 'source-over'; lg.clearRect(0, 0, w, h);
    for (let i = 0, n = Math.min(60, Math.ceil((w * h) / (sz * sz * 2.2))); i < n; i++) {
      const bx = (FK.hash(i, 11 + s) * w + 18 * FK.noise(T * 0.12 + i, 3, 5 + s) + 6 * T) % (w + 1);
      const by = FK.hash(i, 12 + s) * h + 10 * FK.noise(T * 0.1 + i, 8, 6 + s);
      const r = sz * (0.7 + 0.9 * FK.hash(i, 13 + s));
      lg.globalAlpha = 0.6 + 0.4 * Math.sin(T * 0.3 + i * 2.3);
      lg.drawImage(blot, bx - r, by - r * 0.55, 2 * r, 1.1 * r);
    }
    lg.globalAlpha = 1; lg.globalCompositeOperation = 'source-in'; lg.fillStyle = c; lg.fillRect(0, 0, w, h);
    g.save(); g.beginPath(); g.rect(x0, y0, w, h); g.clip(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = a;
    g.drawImage(layer, x0, y0); g.restore();
  };
})();
