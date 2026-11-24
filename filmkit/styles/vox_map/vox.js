// vox-map style pack, entry point. Manifest helpers: ["styles/vox_map/vox"]; the film's shots/vox.js calls FK.vox().
// Reads /story_resolved.json (frames numeric; written by filmkit.styles.vox_map.build), draws everything in code.
// Brief: docs/styles/vox-map/PROMPT.md (a third-party post, credited there). Pure in t: any frame renders alone.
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
  FK.vox = () => {
    const S = J('/story_resolved.json'), W = FK.W || 1920, H = FK.H || 1080, fps = S.fps || 30, K = S.camera, A = T.anim;
    let man = {}; try { man = J('/manifest.json'); } catch (e) { /* no manifest: no paper texture */ }
    const E = S.elements.map((e, i) => ({ ...e, i, end: e.end ?? 1e9, fig: S.fig })), live = (e, f) => f >= e.at && f < e.end;
    const SH = [...E].sort((a, b) => (b.type === 'sheet') - (a.type === 'sheet'));
    let M, I, L;
    const camAt = f => { // smoothstep between keys over `dur` frames from `at`; zoom in log space
      let a = K[0];
      for (let i = 1; i < K.length; i++) {
        const b = K[i], u = sm(clamp((f - b.at) / b.dur)); if (f <= b.at) break;
        if (f < b.at + b.dur) return { lon: FK.lerp(a.lon, b.lon, u), lat: FK.lerp(a.lat, b.lat, u), z: FK.lerpLog(a.zoom, b.zoom, u) };
        a = b;
      }
      return { lon: a.lon, lat: a.lat, z: a.zoom };
    };
    const along = (sp, u) => { // point and tangent angle at fraction u of a dense polyline's length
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
      for (const e of E) if (e.type === 'reveal' && f >= e.at) M.sweep(g, c, e.region, clamp((f - e.at) / A.sweep)); // yellow stays once painted
      const px = (lon, lat, dx = 0, dy = 0) => { const [x, y] = c.s(lon, lat); return [x + dx, y + dy]; };
      const spl = e => I.spline(e.pts.map(([lo, la]) => c.s(lo, la)));
      for (const e of E) { // ink under the paper
        if (!live(e, f) || f < e.at) continue;
        if (e.type === 'arrow' || e.type === 'trail') { const sp = spl(e), len = along(sp, 1)[3]; I.arrow(g, sp, clamp((f - e.at) / clamp(len / 70, ...T.ink.reveal)), sd, e.dashed || e.type === 'trail'); }
        if (e.type === 'circle') I.circle(g, ...c.s(e.lon, e.lat), e.r || 60, clamp((f - e.at) / 12), sd);
        if (e.type === 'x') I.cross(g, ...c.s(e.lon, e.lat), f - e.at, sd);
      }
      let word = null;
      for (const e of SH) { // paper, marker notes (sheets first, so a highlight finds its word)
        if (!live(e, f) || f < e.at) continue;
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
          L.piece(g, e.kind, sad || e.sad, x, y, sad ? f - e.swap_sad : k, e.i, f, e.scale || 1);
        } else if ((e.type === 'arrow' || e.type === 'trail') && e.mover) { // the prop rides the arrow's spline, then lands
          const sp = spl(e), a = along(sp, sm(clamp((k - 4) / (e.type === 'trail' ? 50 : 40)))), kk = k < 6 ? k : 6 + Math.max(0, f - e.at - 46);
          L.piece(g, e.mover, false, a[0], a[1], kk, e.i, f, e.scale || 0.8);
        }
      }
      if (man.images && man.images.paper && FK.A.paper) { // finish: paper texture multiplied over every frame
        g.save(); g.globalCompositeOperation = 'multiply'; g.drawImage(FK.A.paper.el, 0, 0, W, H); g.restore();
      }
      g.save(); g.fillStyle = C.ink; g.globalAlpha = 0.5; const ds = Math.floor(f / A.boil_every); // dust, swapped every 8 frames
      for (let i = 0; i < 28; i++) { g.beginPath(); g.ellipse(FK.hash(i, ds * 3) * W, FK.hash(i + 99, ds * 3 + 1) * H, 0.8 + FK.hash(i, ds) * 2, 0.6 + FK.hash(i + 5, ds) * 1.4, FK.hash(i, 7) * 3, 0, 7); g.fill(); }
      g.restore();
    };
    FK.shot({ id: 'vox', assets: man.images && man.images.paper ? ['paper'] : [], draw: (g, t) => draw(g, t) });
    return { draw, camAt };
  };
})();
