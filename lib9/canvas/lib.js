// lib9 canvas compositor: pure-function frames. window.lib9.frame(spec, t) draws a whole frame; no state between frames.
// spec = {w,h,layers:[{img:id, x,y, s, rot, a, tint:{c,a}, shadow:{w,h,a}, par:k, sway:{amp,hz}}], water:{y,amp}, grade:[{mode,c,a}], vignette:a}
(() => {
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const ease = { linear: t => t, inOut: t => t < .5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t), out: t => 1 - (1 - t) * (1 - t) };
  const keys = (tr, t) => {  // tr: [[time,value,ease?],...] numbers only
    if (t <= tr[0][0]) return tr[0][1];
    for (let i = 0; i < tr.length - 1; i++) if (t < tr[i + 1][0]) { const [a, v, e] = tr[i], [b, w] = tr[i + 1]; return v + (w - v) * (ease[e || 'linear'])((t - a) / (b - a)); }
    return tr[tr.length - 1][1];
  };
  const val = (v, t) => Array.isArray(v) ? keys(v, t) : (v ?? 0);  // number or keyframe track
  const hash = i => { let h = Math.imul(i | 0, 374761393); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  const noise = x => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return (hash(i) + (hash(i + 1) - hash(i)) * u) * 2 - 1; };
  const cache = new Map();
  const tint = (id, el, c, a) => { const k = id + c + a; if (cache.has(k)) return cache.get(k);
    const r = document.createElement('canvas'); r.width = el.width; r.height = el.height; const g = r.getContext('2d');
    g.drawImage(el, 0, 0); g.globalCompositeOperation = 'multiply'; g.globalAlpha = a; g.fillStyle = c; g.fillRect(0, 0, r.width, r.height);
    g.globalAlpha = 1; g.globalCompositeOperation = 'destination-in'; g.drawImage(el, 0, 0); cache.set(k, r); return r; };
  const shadow = (g, x, y, w, h, a) => { g.save(); g.globalCompositeOperation = 'multiply'; g.translate(x, y); g.scale(1, h / w);
    const r = g.createRadialGradient(0, 0, 0, 0, 0, w / 2); r.addColorStop(0, `rgba(43,42,85,${a})`); r.addColorStop(1, 'rgba(43,42,85,0)');
    g.fillStyle = r; g.beginPath(); g.arc(0, 0, w / 2, 0, 7); g.fill(); g.restore(); };
  function frame(spec, t) {
    const c = document.getElementById('c'), g = c.getContext('2d'), cam = spec.cam ? [val(spec.cam.x, t), val(spec.cam.y, t)] : [0, 0];
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height);
    for (const L of spec.layers) {
      let el = window.lib9.imgs[L.img]; if (!el) throw new Error('image not loaded: ' + L.img);
      if (L.tint) el = tint(L.img, el, L.tint.c, L.tint.a);
      const par = L.par ?? 1, x = val(L.x, t) - cam[0] * par, y = val(L.y, t) - cam[1] * par, s = val(L.s ?? 1, t);
      if (L.shadow) shadow(g, x, y, L.shadow.w, L.shadow.h, L.shadow.a ?? .4);
      g.save(); g.translate(x, y); g.rotate(val(L.rot, t) + (L.sway ? noise(t * L.sway.hz) * L.sway.amp : 0)); g.scale(s, s);
      g.globalAlpha = L.a ?? 1; g.drawImage(el, -(L.ax ?? el.width / 2), -(L.ay ?? el.height)); g.restore();
    }
    if (spec.water) { const { y, amp = 3 } = spec.water, h = c.height - y, snap = g.getImageData(0, 0, c.width, c.height); // sine-shifted rows below the waterline
      const out = g.createImageData(c.width, h); for (let r = 0; r < h; r++) { const dx = Math.round(Math.sin(r / 9 + t * 2) * amp * r / h);
        for (let x = 0; x < c.width; x++) { const sx = clamp(x + dx, 0, c.width - 1), si = ((y - 1 - Math.min(r, y - 1)) * c.width + sx) * 4, di = (r * c.width + x) * 4; for (let k = 0; k < 4; k++) out.data[di + k] = snap.data[si + k]; } }
      g.putImageData(out, 0, y); }
    for (const l of spec.grade || []) { g.globalCompositeOperation = l.mode || 'multiply'; g.globalAlpha = l.a ?? 1; g.fillStyle = l.c; g.fillRect(0, 0, c.width, c.height); }
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    if (spec.vignette) { const r = g.createRadialGradient(c.width / 2, c.height / 2, c.height * .5, c.width / 2, c.height / 2, c.width * .65);
      r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, `rgba(0,0,0,${spec.vignette})`); g.fillStyle = r; g.fillRect(0, 0, c.width, c.height); }
  }
  window.lib9 = { imgs: {}, frame, keys, noise };
})();
