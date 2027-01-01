// vox-map style pack, entry point. Manifest helpers: ["styles/vox_map/vox"]; the film's shots/vox.js calls FK.vox().
// Reads /story_resolved.json (frames numeric; written by filmkit.styles.vox_map.build), draws everything in code.
// Source brief: docs/styles/vox-map/SOURCE.md (a third-party post, summarised there). Pure in t: any frame renders alone.
(() => {
  const FK = window.FK, V = (FK.vox_ = FK.vox_ || {}), DIR = '/filmkit/styles/vox_map/';
  const J = u => { const x = new XMLHttpRequest(); x.open('GET', u, false); x.send(); if (x.status >= 400) throw new Error('vox: cannot read ' + u); return JSON.parse(x.responseText); };
  const T = J(DIR + 'tokens.json');
  const js = u => new Promise((ok, no) => { const s = document.createElement('script'); s.onload = ok; s.onerror = () => no(new Error('load failed ' + u)); s.src = u; document.head.appendChild(s); });
  if (typeof document !== 'undefined' && !V.map) FK.wait.push(['map', 'ink', 'collage'].reduce((p, n) => p.then(() => js(`${DIR}${n}.js`)), Promise.resolve()));
  if (typeof FontFace !== 'undefined') {
    const f = T.fonts, d = { weight: '400 700' };
    for (const [fam, file, o] of [[f.serif, 'serif', d], [f.serif, 'serif_italic', { ...d, style: 'italic' }], [f.marker, 'marker', {}], [f.type, 'type', {}], [f.display, 'display', {}]]) {
      FK.wait.push(new FontFace(fam, `url(${DIR}fonts/${f.files[file]})`, o).load().then(ff => document.fonts.add(ff)));
    }
  }
  const sm = u => u * u * (3 - 2 * u), clamp = FK.clamp, C = T.palette;
  V.elements = V.elements || {}; // FK.vox_.elements[type] = (g, e, f, c) => {}: the film draws that element type (extras on), in the pack's paper layer
  V.pieces = V.pieces || {}; // film-local piece kinds: V.pieces[kind] = [w, h, ax, ay, draw(g)], cut like the pack's own (collage.js)
  FK.vox = (opt = {}) => { // opt.extras: the opt-in additions below (flip, captions, credit, label, endcard, nohead arrows, bigger crosses); bare FK.vox() draws the pack only
    const S = J('/story_resolved.json'), W = FK.W || 1920, H = FK.H || 1080, fps = S.fps || 30, K = S.camera, A = T.anim;
    let man = {}; try { man = J('/manifest.json'); } catch (e) { /* no manifest: no paper texture */ }
    const E = S.elements.map((e, i) => ({ ...e, i, end: e.end ?? 1e9, fig: S.fig })), live = (e, f) => f >= e.at && f < e.end;
    const SH = [...E].sort((a, b) => (b.type === 'sheet') - (a.type === 'sheet'));
    let M, I, L;
    const X = !!opt.extras && T.extras, XT = X || {}, sw = W / 1920, num = (a, b) => (a == null ? b : a), tm = X && S.captions ? J('/timing.json') : null;
    const put = (g, e, kind, sad, x, y, k, f, s) => { // flip: mirror a piece or mover about its anchor
      const one = o => { const a = { kind, sad, x, y, k, s, ...o }; // pieceFx(g, e, f, draw, p): draw(o) draws the piece, o overriding kind, sad, x, y, k, s; p holds those values
        if (X && e.flip) { g.save(); g.translate(2 * a.x, 0); g.scale(-1, 1); L.piece(g, a.kind, a.sad, a.x, a.y, a.k, e.i, f, a.s); g.restore(); } else L.piece(g, a.kind, a.sad, a.x, a.y, a.k, e.i, f, a.s); };
      if (X && V.pieceFx) V.pieceFx(g, e, f, one, { kind, sad, x, y, k, s }); else one();
    };
    const camAt = f => { // smoothstep between keys over `dur` frames from `at`; zoom in log space
      let a = K[0];
      for (let i = 1; i < K.length; i++) {
        const b = K[i]; if (f <= b.at) break;
        if (f < b.at + b.dur) { const u = sm(clamp((f - b.at) / b.dur)); return { lon: FK.lerp(a.lon, b.lon, u), lat: FK.lerp(a.lat, b.lat, u), z: FK.lerpLog(a.zoom, b.zoom, u) }; }
        a = b;
      }
      return { lon: a.lon, lat: a.lat, z: a.zoom };
    };
    const along = (sp, u) => { // point and tangent angle at fraction u of a dense polyline's length
      if (!sp.length) return [0, 0, 0, 0];
      if (sp.length === 1) return [sp[0][0], sp[0][1], 0, 0];
      const c = [0]; sp.forEach((p, i) => i && c.push(c[i - 1] + Math.hypot(p[0] - sp[i - 1][0], p[1] - sp[i - 1][1])));
      const d = c[c.length - 1] * clamp(u); let j = 1; while (j < sp.length - 1 && c[j] < d) j++;
      const a = sp[j - 1], b = sp[j], t = (d - c[j - 1]) / (c[j] - c[j - 1] || 1);
      return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, Math.atan2(b[1] - a[1], b[0] - a[0]), c[c.length - 1]];
    };
    const draw = (g, t) => {
      if (!M) { M = V.map(S, T, W, H); I = V.ink(T, W, H); L = V.collage(T, W, H); }
      const f = A.twos * Math.floor((t * fps) / A.twos + 1e-6), sd = Math.floor(f / A.boil_every) % A.boil_seeds, c = M.cam(camAt(f));
      c.x += ((FK.hash(1, sd) - 0.5) * 1.5) / c.z; c.y += ((FK.hash(2, sd) - 0.5) * 1.5) / c.z; // the engraving boils too
      M.draw(g, c);
      if (X) for (const e of E) if (e.type === 'label' && f >= e.at) { // a map label that fades in on its cue and then stays (the pack's own labels are always on)
        const [x, y] = c.s(e.lon, e.lat), z = (e.size || 36) * c.z;
        g.save(); g.globalAlpha = Math.min(1, (f - e.at + 2) / 10); g.fillStyle = C.ink; g.textAlign = 'center'; g.textBaseline = 'middle';
        g.font = `${z}px "${T.fonts.serif}"`; g.letterSpacing = z * 0.28 + 'px'; g.fillText(e.text, x, y); g.restore();
      }
      for (const e of E) if (e.type === 'reveal' && f >= e.at) M.sweep(g, c, e.region, clamp((f - e.at) / A.sweep)); // yellow stays once painted
      const px = (lon, lat, dx = 0, dy = 0) => { const [x, y] = c.s(lon, lat); return [x + dx, y + dy]; };
      const spl = e => I.spline((Array.isArray(e.pts) ? e.pts : []).filter(q => Array.isArray(q) && Number.isFinite(q[0]) && Number.isFinite(q[1])).map(([lo, la]) => c.s(lo, la)));
      for (const e of E) { // ink under the paper
        if (!live(e, f)) continue;
        if (e.type === 'arrow' || e.type === 'trail') {
          const sp = spl(e);
          if (sp.length > 1) { const len = along(sp, 1)[3], u = clamp((f - e.at) / clamp(len / 70, ...T.ink.reveal)); if (X && e.dashed === 'nohead') I.line(g, sp, u, sd, {}); else I.arrow(g, sp, u, sd, e.dashed || e.type === 'trail'); }
        }
        if (e.type === 'circle') I.circle(g, ...c.s(e.lon, e.lat), e.r || 60, clamp((f - e.at) / 12), sd);
        if (e.type === 'x') {
          const cs = X ? num(S.cross_scale, XT.cross) : 1; // the ink X, scaled about its centre
          if (cs === 1) I.cross(g, ...c.s(e.lon, e.lat), f - e.at, sd); else { g.save(); g.translate(...c.s(e.lon, e.lat)); g.scale(cs, cs); I.cross(g, 0, 0, f - e.at, sd); g.restore(); }
        }
      }
      let word = null;
      for (const e of SH) { // paper, marker notes (sheets first, so a highlight finds its word)
        if (!live(e, f)) continue;
        if (X && V.elements[e.type]) { V.elements[e.type](g, e, f, c); continue; }
        const k = f - e.at, [x, y] = e.lon == null ? [0, 0] : px(e.lon, e.lat, e.dx, e.dy), on = e.lon == null || x > -500 && x < W + 500 && y > -500 && y < H + 500;
        if (e.type === 'title') L.title(g, e, k, f);
        else if (e.type === 'sheet') word = L.sheet(g, e, k, f);
        else if (e.type === 'highlight' && word) I.highlight(g, word.x0, word.x1, word.y + 30, clamp(k / 10));
        else if (!on) continue;
        else if (e.type === 'tag') L.tag(g, e.text, x, y, k, e.i, f, e.size || 24);
        else if (e.type === 'x' && e.tag) L.tag(g, e.tag, ...px(e.lon, e.lat, 0, 62), Math.max(0, k - 6), e.i, f);
        else if (e.type === 'ransom') L.ransom(g, e.text, x, y, k, e.i, f, e.size || 96);
        else if (e.type === 'note') I.note(g, e.text, x, y, e.size || 64, k, e.i * 5 + sd);
        else if (e.type === 'piece') {
          const sad = e.swap_sad != null && f >= e.swap_sad;
          put(g, e, e.kind, sad || e.sad, x, y, sad ? f - e.swap_sad : k, f, e.scale || 1);
        } else if ((e.type === 'arrow' || e.type === 'trail') && e.mover) { // the prop rides the arrow's spline, then lands
          const sp = spl(e);
          if (sp.length) { const a = along(sp, sm(clamp((k - 4) / (e.type === 'trail' ? 50 : 40)))), kk = k < 6 ? k : k < 46 ? 11 : k - 40; put(g, e, e.mover, false, a[0], a[1], kk, f, e.scale || 0.8); }
        }
      }
      if (man.images && man.images.paper && FK.A.paper) { // finish: paper texture multiplied over every frame
        g.save(); g.globalCompositeOperation = 'multiply'; g.drawImage(FK.A.paper.el, 0, 0, W, H); g.restore();
      }
      g.save(); g.fillStyle = C.ink; g.globalAlpha = 0.5; const ds = Math.floor(f / A.boil_every); // dust, swapped every 8 frames
      for (let i = 0; i < 28; i++) { g.beginPath(); g.ellipse(FK.hash(i, ds * 3) * W, FK.hash(i + 99, ds * 3 + 1) * H, 0.8 + FK.hash(i, ds) * 2, 0.6 + FK.hash(i + 5, ds) * 1.4, FK.hash(i, 7) * 3, 0, 7); g.fill(); }
      g.restore();
    };
    // extras, drawn over the finished frame: typed captions, standing label, end card, typed credit.
    // Sizes and offsets scale by kk = min(W/1920, H/1080), widths and x positions by sw = W/1920 (exact at 1920x1080).
    const kk = Math.min(sw, H / 1080), fonts = T.fonts;
    const strip = (g, text, shown, cx, cy, size, bg, seed, left, avoid) => { // left >= 0: at least that margin on the left (a longer strip grows rightwards); < 0: that margin from the right edge; avoid: a box to sit below
      g.save(); g.font = `${size}px "${fonts.type}"`; g.letterSpacing = kk + 'px';
      let s = size; const full = g.measureText(text).width, fit = XT.fit * sw; if (full > fit) { s = Math.floor((size * fit) / full); g.font = `${s}px "${fonts.type}"`; }
      const pad = XT.strip_pad, w = g.measureText(text).width + pad[0] * kk, h = s + pad[1] * kk;
      if (left < 0) cx = W + left - w / 2; else if (left != null) cx = Math.max(cx, w / 2 + left);
      if (avoid && cx - w / 2 < avoid.x1 && cx + w / 2 > avoid.x0 && cy - h / 2 < avoid.y1 && cy + h / 2 > avoid.y0) cy = avoid.y1 + h / 2 + 8 * kk; // two strips never overlap
      g.translate(cx, cy); g.rotate(((FK.hash(seed, 3) - 0.5) * XT.strip_rot * Math.PI) / 180);
      g.shadowColor = 'rgba(29,28,32,0.32)'; g.shadowOffsetX = 5 * kk; g.shadowOffsetY = 7 * kk; g.shadowBlur = 6 * kk;
      g.fillStyle = bg; g.fillRect(-w / 2, -h / 2, w, h); g.shadowColor = 'transparent';
      g.fillStyle = C.ink; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(shown, -w / 2 + pad[0] * kk / 2, 3 * kk); g.restore();
      return { x0: cx - w / 2, x1: cx + w / 2, y0: cy - h / 2, y1: cy + h / 2 };
    };
    const card = (g, lines, k) => { // a bold first line, then plain lines, shrunk to fit; a tall card (a full credit list) scales down and re-centres inside the frame
      const q = XT.endcard, w = q.w * sw, st = q.step * kk, h = (130 + lines.length * q.step) * kk, m2 = 130 * kk, m = 24 * kk, cy = q.y * kk;
      const sc = Math.min(A.slap[Math.min(2, k >> 1)], (W - 2 * m) / w, (H - 2 * m) / h), y = Math.min(Math.max(cy, (h * sc) / 2 + m), H - m - (h * sc) / 2);
      g.save(); g.translate(W / 2, y); g.rotate(-0.008); g.scale(sc, sc);
      g.shadowColor = 'rgba(29,28,32,0.32)'; g.shadowOffsetX = 5 * kk; g.shadowOffsetY = 7 * kk; g.shadowBlur = 6 * kk; g.fillStyle = C.sheet; g.fillRect(-w / 2, -h / 2, w, h); g.shadowColor = 'transparent';
      g.strokeStyle = C.ink; g.lineWidth = 2 * kk; g.strokeRect(-w / 2 + 14 * kk, -h / 2 + 14 * kk, w - 28 * kk, h - 28 * kk); g.fillStyle = C.ink; g.textAlign = 'center'; g.textBaseline = 'middle';
      lines.forEach((l, i) => { const z0 = q.sizes[i ? 1 : 0] * kk, fn = z => `${i ? '' : 'bold '}${z}px "${fonts.serif}"`; g.font = fn(z0); const m = g.measureText(l).width; if (m > w - m2) g.font = fn(Math.floor((z0 * (w - m2)) / m)); g.fillText(l, 0, -h / 2 + 118 * kk + i * st); });
      g.restore();
    };
    const words = tm ? tm.words.map(w => ({ ...w, f: (tm.voice_start_frame || 0) + Math.round(w.t0 * fps) })) : [], beats = S.beats || [];
    const extra = (g, t) => {
      const f = A.twos * Math.floor((t * fps) / A.twos + 1e-6);
      if (S.captions) {
        const q = { ...XT.caption, ...(S.captions === true ? {} : S.captions) }; let b = -1; for (let i = 0; i < beats.length; i++) if (f >= beats[i]) b = i;
        if (b >= 0) {
          const ws = words.filter(w => w.beat === b), n = ws.filter(w => f >= w.f - A.twos).length;
          const sheet = E.some(e => e.type === 'sheet' && e.at >= beats[b] && e.at < (beats[b + 1] || 1e9)); // the whole beat, so the strip does not jump mid-sentence
          if (n) {
            const all = ws.map(w => w.w), y = H - (sheet ? q.sheet_up : q.bottom * kk), sz = q.size * kk;
            g.save(); g.font = `${sz}px "${fonts.type}"`; g.letterSpacing = kk + 'px'; const long = g.measureText(all.join(' ')).width > XT.fit * sw * 1.2; g.restore();
            if (!long) strip(g, all.join(' '), all.slice(0, n).join(' '), W / 2, y, sz, C.sheet, b + 50);
            else { // a long sentence wraps onto two strips instead of shrinking to fit one
              let k = 1; const half = all.join(' ').length / 2; while (k < all.length - 1 && all.slice(0, k + 1).join(' ').length <= half) k++;
              const top = all.slice(0, k), bot = all.slice(k), lh = sz + XT.strip_pad[1] * kk + 12 * kk;
              strip(g, top.join(' '), top.slice(0, n).join(' '), W / 2, y - lh, sz, C.sheet, b + 50);
              if (n > k) strip(g, bot.join(' '), bot.slice(0, n - k).join(' '), W / 2, y, sz, C.sheet, b + 51);
            }
          }
        }
      }
      const lab = typeof S.label === 'string' && S.label ? strip(g, S.label, S.label, 0, XT.label.y * kk, num(S.label_size, XT.label.size) * kk, C.sheet, 5, -XT.label.margin * kk) : null;
      if (S.endcard && f >= S.frames - S.endcard.frames) {
        const lines = Array.isArray(S.endcard.lines) ? S.endcard.lines.filter(l => typeof l === 'string') : [];
        if (lines.length) card(g, lines, f - (S.frames - S.endcard.frames));
      }
      if (typeof S.credit === 'string' && S.credit) { // after the pull-out settles
        const q = XT.credit, c0 = beats.length ? beats[beats.length - 1] + q.wait : Infinity, chars = [...S.credit];
        if (f >= c0) { const at = S.credit_at || q.at, bg = S.credit_bg || q.bg; strip(g, S.credit, chars.slice(0, Math.floor((f - c0) * q.rate) + 1).join(''), at[0] * sw, at[1] * kk, q.size * kk, C[bg] || bg, 7, q.left * kk, lab); }
      }
    };
    const full = X ? (g, t) => { draw(g, t); extra(g, t); } : draw;
    FK.shot({ id: 'vox', assets: man.images && man.images.paper ? ['paper'] : [], draw: (g, t) => full(g, t) });
    return { draw: full, camAt };
  };
})();
