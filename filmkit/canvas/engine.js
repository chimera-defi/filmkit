// filmkit canvas engine (page side): FK.init -> FK.load(a, b) -> FK.renderT(T) / FK.jpeg(k, q) / FK.sheet(times)
(() => {
  const FK = window.FK, SHOTS = {}, A = (FK.A = {}), MAN = { images: {}, cycles: {}, clips: {} };
  let TL, W = 1920, H = 1080, g, off, offg, canvas, cur, ONLY, CL = {};
  const get = url => fetch(url).then(r => (r.ok ? r.json() : {}));
  const load = (e, url) => new Promise((ok, no) => {
    Object.assign(e, { onload: () => ok(e), onerror: () => no(new Error('load failed ' + url)), src: url });
    if (e.tagName === 'SCRIPT') document.head.appendChild(e);
  });
  const img = url => load(new Image(), url);
  FK.mk = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h }); // scratch canvas
  const blurUrl = (id, s) => `/.fk_cache/blur/${id.replace(/\W/g, '_')}_b${s}.jpg`; // render.js --prep writes these
  FK.wait = []; // helpers push promises (fonts, sub-scripts); FK.init awaits them before any shot
  FK.shot = d => { SHOTS[d.id] = d; };
  function setScale(s) { // canvas pixels = logical size * s
    FK.scale = s;
    const even = n => Math.max(2, 2 * Math.round(n * s / 2)); // yuv420p needs even dimensions
    for (const [c, x] of [[canvas, g], [off, offg]]) {
      c.width = even(W); c.height = even(H); x.setTransform(c.width / W, 0, 0, c.height / H, 0, 0);
    }
  }
  const cover = (g, im, id, o = {}) => { // cover-fit draw; P.pt maps image px to layer coords
    const w = im.naturalWidth, h = im.naturalHeight, s = Math.max(W / w, H / h) * (o.cover || 1);
    const k = (f, n) => FK.clamp(f ?? 0.5, n, 1 - n);          // keep the window inside the image: no edge shows
    const kf = (f, n) => (o.free ? f ?? 0.5 : k(f, n)); // o.free: no clamp, an edge may show (an older plate)
    const fx = kf(o.fx, W / (2 * w * s)), fy = kf(o.fy, H / (2 * h * s));
    const x = W / 2 + (o.dx || 0) - fx * w * s, y = H / 2 + (o.dy || 0) - fy * h * s;
    g.drawImage(im, x, y, w * s, h * s);
    return { id, el: im, s, x, y, w, h, pt: (px, py) => [x + px * s, y + py * s] };
  };
  function builtin(s) { // `src` + `move` (cover-fit still, smoothstep zoom/pan) or `clip`: no script needed
    const key = s.src ? 'src:' + s.src : 's:' + s.id, mv = s.move || [1, 1, 0.5, 0.5, 0.5, 0.5];
    return { id: s.id, assets: [key], draw(g, t, u) {
      const e = FK.ease.inOut(FK.clamp(u)), l = (i, j) => FK.lerp(mv[i], mv[j], e);
      if (s.clip) return FK.clip(g, key, t, { zoom: l(0, 1) });
      cover(g, A[key].el, key, { cover: l(0, 1), fx: l(2, 4), fy: l(3, 5) });
    } };
  }
  FK.init = async (o = {}) => {
    TL = FK.TL = await (await fetch('/timeline.json')).json();
    W = FK.W = TL.w || 1920; H = FK.H = TL.h || 1080;
    const m = await get('/manifest.json');
    for (const k in MAN) Object.assign(MAN[k], m[k] || {});
    CL = await get('/.fk_cache/clips.json');
    for (const h of (TL.endcard && !(m.helpers || []).includes('endcard') ? [...(m.helpers || []), 'endcard'] : m.helpers) || []) { // opt-in helper scripts, in order, before any shot
      if (!(h.includes('/') ? /^[a-z_]+(\/[a-z_]+)+$/ : /^[a-z]+$/).test(h)) throw new Error('bad helper name ' + h);
      await load(document.createElement('script'), `/filmkit/${h.includes('/') ? h : 'helpers/' + h}.js`);
    }
    await Promise.all(FK.wait);
    for (const l of m.libs || []) { // film-local scripts (paths inside the film dir), after helpers, before shots
      if (/^\/|(^|\/)\.\.(\/|$)|\\/.test(l)) throw new Error('bad lib path ' + l);
      await load(document.createElement('script'), '/' + l);
    }
    if (o.shot && !TL.shots.some(s => s.id === o.shot)) { // shot alone, not in the timeline: script shots/ID.js
      await load(document.createElement('script'), `/shots/${o.shot}.js`);
    }
    ONLY = o.shot && (TL.shots.find(s => s.id === o.shot) || { id: o.shot, start: 0, end: 60, in: { type: 'cut' } });
    for (const s of TL.shots) {
      if (s.draw) await load(document.createElement('script'), '/' + s.draw); else SHOTS[s.id] = builtin(s);
    }
    canvas = document.getElementById('c'); off = document.createElement('canvas');
    g = canvas.getContext('2d'); offg = off.getContext('2d');
    setScale(o.scale || 1);
  };
  FK.load = async (a, b) => {
    const ids = new Set();
    // Only the dissolve already active at a can need a shot before the range.
    const first = ONLY ? null : FK.shotAt(TL, a);
    const shots = ONLY ? [ONLY] : TL.shots.slice(first.i - (first.prev ? 1 : 0), FK.shotAt(TL, b).i + 1);
    for (const s of shots) SHOTS[s.id].assets.forEach(x => ids.add(x));
    const jobs = [], frames = (a, urls) => jobs.push(Promise.all(urls.map(img)).then(f => { a.frames = f; }));
    for (const id of ids) {
      if (A[id]) continue;
      const im = MAN.images[id], cy = MAN.cycles[id], cp = CL[id], a = (A[id] = { m: im || cy || {} });
      if (id.startsWith('src:') || im) jobs.push(img('/' + (im ? im.file : id.slice(4))).then(e => { a.el = e; }));
      else if (cy) frames(a, cy.frames.map(f => '/' + f));
      else if (cp) {
        const dir = '/.fk_cache/clip_' + id.replace(/\W/g, '_') + '/';
        a.m = { fps: cp.fps };
        frames(a, Array.from({ length: cp.n }, (_, i) => dir + String(i + 1).padStart(5, '0') + '.jpg'));
      } else throw new Error('asset not in manifest: ' + id);
      if (im && im.blur) { // [8, 24]: copies made by render.js --prep; {"8": "f.jpg"}: files used as they are
        const bl = Array.isArray(im.blur) ? im.blur.map(s => [s, blurUrl(id, s)])
          : Object.entries(im.blur).map(([s, f]) => [+s, '/' + f]);
        jobs.push(Promise.all(bl.map(([s, u]) => img(u).then(e => [s, e])))
          .then(r => { a.bl = r.sort((p, q) => p[0] - q[0]); }));
      }
    }
    await Promise.all(jobs);
  };
  const need = id => {
    if (!(A[id] && (A[id].el || A[id].frames))) throw new Error('asset not loaded: ' + id);
    return A[id];
  };
  FK.at = name => FK.cue(TL, name, cur.id);
  FK.camera = (g, c) => (FK.lock && (c = { t: c.t }), { // render.js --lock: identity camera, for evidence stills
    layer(d, fn, o) { g.save(); g.transform(...FK.camMatrix(c, d, o, W, H)); fn(g); g.restore(); },
    toScreen: (d, x, y, o) => FK.apply(FK.camMatrix(c, d, o, W, H), x, y),
  });
  FK.blurPick = (id, b = 0) => { // [lowerImg, upperImg, mix]: the two nearest levels of [0, ...manifest "blur"]
    const a = need(id), lv = [[0, a.el], ...(a.bl || [])];
    if (b > 0 && lv.length < 2) throw new Error('plate has no blur copies: ' + id);
    b = FK.clamp(b, 0, lv[lv.length - 1][0]);
    let i = 0; while (i < lv.length - 2 && b >= lv[i + 1][0]) i++;
    const nx = lv[i + 1] || lv[i];
    return [lv[i][1], nx[1], nx === lv[i] ? 0 : (b - lv[i][0]) / (nx[0] - lv[i][0])];
  };
  FK.plate = (g, id, o = {}) => { // o.blur (px) crossfades the two nearest blur copies
    const [lo, hi, m] = FK.blurPick(id, o.blur), P = cover(g, lo, id, o), pa = g.globalAlpha;
    if (m > 0.01) { g.globalAlpha = pa * m; g.drawImage(hi, P.x, P.y, P.w * P.s, P.h * P.s); g.globalAlpha = pa; }
    return { ...P, el: need(id).el, blur: o.blur || 0 };
  };
  FK.clipN = (id, t, o = {}) => { // source frame index shown at t: from + floor(t * rate), then o.map, clamped
    const a = need(id), n = (o.from || 0) + Math.floor(t * (o.rate ?? a.m.fps) + 1e-6);
    return FK.clamp(o.map ? o.map(n) : n, 0, a.frames.length - 1);
  };
  FK.clip = (g, id, t, o = {}) => { // zoom >= 1 and fx/fy clamped (cover) so no clip edge shows; dx, dy after the clamp
    if (FK.lock) o = { ...o, zoom: 1, fx: 0.5, fy: 0.5, dx: 0, dy: 0 };
    const n = FK.clipN(id, t, o);
    return { ...cover(g, need(id).frames[n], id, { ...o, cover: Math.max(1, o.zoom || 1) }), n };
  };
  const rgb = c => (Array.isArray(c) ? c
    : [1, 3, 5].map(i => parseInt(c.length < 5 ? c[(i + 1) >> 1].repeat(2) : c.substr(i, 2), 16)));
  const tints = new Map();
  const tinted = (key, im, c, a = 0.5, mode = 'multiply') => { // alpha kept: transparent pixels are never veiled
    const k = [key, c, a, mode].join('|'), mul = mode === 'multiply';
    if (!tints.has(k)) {
      const r = document.createElement('canvas'); // im may be an image or a canvas (a composed sprite)
      const w = (r.width = im.naturalWidth || im.width), h = (r.height = im.naturalHeight || im.height);
      const x = r.getContext('2d');
      x.drawImage(im, 0, 0); x.globalCompositeOperation = mode;
      x.fillStyle = mul ? `rgb(${rgb(c).map(v => Math.round(255 + (v - 255) * a))})` : c;
      x.globalAlpha = mul ? 1 : a; x.fillRect(0, 0, w, h);
      x.globalAlpha = 1; x.globalCompositeOperation = 'destination-in'; x.drawImage(im, 0, 0);
      tints.set(k, r);
    }
    return tints.get(k);
  };
  FK.rgb = rgb; FK.tinted = tinted; FK.need = need;
  FK.img = id => { if (!need(id).el) throw new Error('asset is not an image: ' + id); return A[id]; };
  FK.cyc = id => { if (!need(id).frames) throw new Error('asset is not a cycle: ' + id); return A[id]; };
  FK.rimmed = (key, im, lx, ly, k, c) => { // thin edge of the sprite facing (lx, ly), k sprite px thick
    const kk = [key, 'rim', lx, ly, k, c].join('|'), n = Math.hypot(lx, ly) || 1;
    if (!tints.has(kk)) {
      const w = im.naturalWidth || im.width, h = im.naturalHeight || im.height, r = FK.mk(w, h), x = r.getContext('2d');
      x.drawImage(im, 0, 0); x.globalCompositeOperation = 'destination-out';
      x.drawImage(im, (-lx / n) * k, (-ly / n) * k);
      x.globalCompositeOperation = 'source-in'; x.fillStyle = c; x.fillRect(0, 0, w, h); tints.set(kk, r);
    }
    return tints.get(kk);
  };
  FK.place = (g, x, y, o = {}) => { // translate, rotate, scale (flip) g: the caller wraps it in save/restore
    g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale((o.flip ? -1 : 1) * (o.sx ?? o.s ?? 1), o.sy ?? o.s ?? 1);
  };
  FK.shadow = (g, x, y, w, h, o = {}) => { // soft multiply ellipse
    const [R, G, B] = rgb(o.c || '#2b2a55'), a = o.a ?? 0.4, gr = g.createRadialGradient(0, 0, 0, 0, 0, w / 2);
    for (const [s, f] of [[0, 1], [0.55, 0.55], [1, 0]]) gr.addColorStop(s, `rgba(${R},${G},${B},${a * f})`);
    g.save(); g.globalCompositeOperation = 'multiply'; g.translate(x, y); g.scale(1, h / w);
    g.fillStyle = gr; g.beginPath(); g.arc(0, 0, w / 2, 0, 7); g.fill(); g.restore();
  };
  FK.place = (g, x, y, o = {}) => { // translate, rotate, scale (flip mirrors x): the transform FK.sprite uses
    g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale((o.flip ? -1 : 1) * (o.sx ?? o.s ?? 1), o.sy ?? o.s ?? 1);
  };
  const rims = new Map(); // rim light: the sprite's edge facing (lx, ly), k px thick in sprite px, filled with c
  FK.rimmed = (key, im, lx, ly, k = 3, c = '#fff1c0') => {
    const kk = [key, lx, ly, k, c].join('|');
    if (!rims.has(kk)) {
      const w = im.naturalWidth || im.width, h = im.naturalHeight || im.height, n = Math.hypot(lx, ly) || 1;
      const r = FK.mk(w, h), x = r.getContext('2d');
      x.drawImage(im, 0, 0); x.globalCompositeOperation = 'destination-out'; x.drawImage(im, -lx / n * k, -ly / n * k);
      x.globalCompositeOperation = 'source-in'; x.fillStyle = c; x.fillRect(0, 0, w, h); rims.set(kk, r);
    }
    return rims.get(kk);
  };
  // o: s|sx,sy, rot, flip, a, op, frame, fx,fy|ax,ay, tint {c,a,mode}, shadow {w,h,a}, blur (live px), rim {dx,dy,k,c,a}
  FK.sprite = (g, id, x, y, o = {}) => {
    const a = need(id), f = o.frame || 0, base = a.frames ? a.frames[f] : a.el;
    const w = base.naturalWidth, h = base.naturalHeight;
    const ax = o.ax ?? (o.fx != null ? o.fx * w : a.m.ax ?? (a.m.fx ?? 0.5) * w); // manifest ax, ay = px
    const ay = o.ay ?? (o.fy != null ? o.fy * h : a.m.ay ?? (a.m.fy ?? 1) * h);
    if (o.shadow) FK.shadow(g, x, y, o.shadow.w, o.shadow.h, { a: o.shadow.a });
    g.save(); FK.place(g, x, y, o);
    if (o.a != null) g.globalAlpha = o.a;
    if (o.op) g.globalCompositeOperation = o.op;
    if (o.blur > 0.3) g.filter = `blur(${o.blur}px)`;
    g.drawImage(o.tint ? tinted(id + '#' + f, base, o.tint.c, o.tint.a, o.tint.mode) : base, -ax, -ay);
    if (o.rim) {
      const r = o.rim; g.filter = 'none'; g.globalCompositeOperation = 'screen'; g.globalAlpha = (o.a ?? 1) * (r.a ?? 0.6);
      g.drawImage(FK.rimmed(id + '#' + f, base, r.dx, r.dy, r.k || 3, r.c || '#fff1c0'), -ax, -ay);
    }
    g.restore();
    return { ax, ay, w, h };
  };
  FK.grade = (g, layers) => layers.forEach(l => {
    g.save(); g.globalCompositeOperation = l.mode || 'multiply'; g.globalAlpha = l.a ?? 1;
    g.fillStyle = l.c; g.fillRect(0, 0, W, H); g.restore();
  });
  FK.vignette = (g, a = 0.35, size = 0.55, outer = H * 1.15) => { // an older film used outer 1250
    const gr = g.createRadialGradient(W / 2, H / 2, H * size, W / 2, H / 2, outer);
    gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(0,0,0,${a})`);
    g.save(); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore();
  };
  const drawShot = (gx, s, T) => {
    FK.shotNow = cur = s; gx.save(); gx.beginPath(); gx.rect(0, 0, W, H); gx.clip();
    SHOTS[s.id].draw(gx, T - s.start, (T - s.start) / (s.end - s.start), FK);
    if (FK.afterShot) FK.afterShot(gx, s, T - s.start); // film hook: grade etc. inside the same clip/save
    gx.restore();
  };
  FK.renderT = T => { // with init({shot}): that shot alone on black, T = shot-local seconds
    if (ONLY) { g.fillStyle = '#000'; g.fillRect(0, 0, W, H); return drawShot(g, ONLY, ONLY.start + T); }
    const r = FK.shotAt(TL, T), f = FK.fadeAlpha(TL, T);
    g.clearRect(0, 0, W, H);
    if (r.prev) {
      drawShot(g, r.prev, T);
      offg.clearRect(0, 0, W, H); drawShot(offg, r.shot, T);
      g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = r.mix; g.drawImage(off, 0, 0); g.restore();
    } else drawShot(g, r.shot, T);
    if (TL.endcard && FK.endcard) FK.endcard(g, T, TL.endcard);
    g.save(); g.globalAlpha = f; g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.restore();
  };
  FK.jpeg = (k, q = 0.95) => { FK.renderT(k / TL.fps); return canvas.toDataURL('image/jpeg', q); };
  FK.sheet = (times, cols = 3, tw = 480) => { // contact sheet as a JPEG data URL, each cell labelled with its time
    const th = Math.round(tw * H / W), big = document.createElement('canvas'), bg = big.getContext('2d');
    big.width = cols * tw; big.height = Math.ceil(times.length / cols) * th;
    const s0 = FK.scale; setScale(tw / W);
    times.forEach((requested, n) => {
      const T = Math.round(requested * TL.fps) / TL.fps;
      FK.renderT(T);
      const x = (n % cols) * tw, y = Math.floor(n / cols) * th;
      bg.drawImage(canvas, x, y, tw, th);
      bg.font = '14px monospace'; bg.fillStyle = '#fff'; bg.fillText(T.toFixed(2) + 's', x + 4, y + 14);
    });
    setScale(s0); return big.toDataURL('image/jpeg', 0.9);
  };
})();
