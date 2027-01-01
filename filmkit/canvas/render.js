// node render.js --project DIR (--still out.jpg --t SEC | --sheet out.jpg (--from S --to S --n 6 | --times a,b)
//   [--cols 3] | --out chunk.mp4 --from F --to F | --prep) [--scale 1] [--q .95] [--lock] [--shot ID]
//   --lock: camera and clip moves off (evidence stills). --shot ID: that shot alone (shots/ID.js if it is not in the
//   timeline; --t / --times are then shot-local).  Playwright: $PW, browser: $CHROME
// --audit [--times a,b]: flag text touching or extending beyond its rect/rounded-rect card, off frame, under 11 px on a 390 px wide screen, low in contrast, overlapping another text, or covered by a later drawing on the main canvas; exit 1 if any.
const path = require('path'), fs = require('fs'), http = require('http'), os = require('os'), cp = require('child_process'), crypto = require('crypto');
const { timelineDuration } = require('./core.js');
try { os.setPriority(Math.max(os.getPriority(), 10)); } catch { /* nice 10 is best effort */ }
const VF_FILTERS = new Set(['scale', 'unsharp', 'format', 'fps', 'crop', 'pad', 'eq', 'hflip', 'vflip', 'transpose', 'hue', 'lut', 'colorbalance', 'noise', 'vignette', 'blend', 'split', 'gblur']);
const num = v => typeof v === 'number' || (typeof v === 'string' && /^-?(\d+\.?\d*|\.\d+)$/.test(v.trim()));
const vfOk = s => {
  if (typeof s !== 'string') return false;
  const segs = s.split(',').filter(x => x.trim());
  if (!segs.length) return true;
  for (const seg of segs) {
    const t = seg.trim();
    const m = t.match(/^([A-Za-z0-9_]+)([=:].*)?$/);
    if (!m || !VF_FILTERS.has(m[1].toLowerCase())) return false;
    if (m[2] && !/^[A-Za-z0-9_.,:/*+\-=]*$/.test(m[2].slice(1))) return false;
  }
  return true;
};
const A = {};
for (let i = 2; i < process.argv.length; i++) {
  const nx = process.argv[i + 1], k = process.argv[i].slice(2);
  A[k] = nx === undefined || nx.startsWith('--') ? true : process.argv[++i];
}
const ROOT = path.resolve(__dirname, '../..'), DIR = path.resolve(A.project || '.');
const timeline = fs.readFileSync(DIR + '/timeline.json'), TL = JSON.parse(timeline);
const MAN = fs.existsSync(DIR + '/manifest.json') ? JSON.parse(fs.readFileSync(DIR + '/manifest.json')) : {};
const scale = parseFloat(A.scale || 1), q = parseFloat(A.q || 0.95), fps = TL.fps;
if (!num(fps)) throw new Error('refusing unsafe timeline fps: ' + JSON.stringify(fps));
if (A.grade !== undefined && !vfOk(A.grade)) throw new Error('refusing unsafe grade filter: ' + JSON.stringify(A.grade));
const duration = timelineDuration(TL);
const total = Math.max(duration > 0 ? 1 : 0, ~~(duration * fps + 0.5));
// A shot-local preview can refer to a script outside the film.
const last = A.shot && A.shot !== true ? Infinity : total - 1;
const frameAt = t => Math.max(0, Math.min(last, Math.round(t * fps)));
const inside = (f, root) => {
  const r = path.relative(root, f);
  return r && !r.startsWith('..') && !path.isAbsolute(r);
};
// make.py links build/<name> to the folder of that name beside build/: exactly those targets count as the film.
const filmRoots = () => {
  const root = fs.realpathSync(DIR);
  return [root, ...['lib', 'shots', 'scenes', 'assets'].map(n => [path.join(root, n), path.join(path.dirname(root), n)])
    .filter(([link, own]) => { try { return fs.lstatSync(link).isSymbolicLink() && fs.realpathSync(link) === own; } catch { return false; } })
    .map(([, own]) => own)];
};
function filmFile(rel) { // a manifest/timeline asset must resolve inside the film (no ../ or symlink escape)
  if (typeof rel !== 'string' || !rel) throw new Error('bad asset path: ' + rel);
  const real = fs.realpathSync(path.resolve(DIR, rel));
  if (!filmRoots().some(r => real === r || inside(real, r))) throw new Error('asset path escapes the film: ' + rel);
  return real;
}
const tempName = file => {
  const ext = path.extname(file);
  return path.join(path.dirname(file), `.${path.basename(file, ext)}.tmp.${process.pid}.${crypto.randomBytes(6).toString('hex')}${ext}`);
};
const destMode = file => { // a regular destination keeps its mode; a new one gets 0666 & ~umask
  let st; try { st = fs.lstatSync(file); } catch { st = null; }
  return st && st.isFile() ? st.mode & 0o777 : 0o666 & ~process.umask();
};
const reserveTemp = (file, mode) => {
  const fd = fs.openSync(file, 'wx', 0o600);
  try { fs.fchmodSync(fd, mode); } finally { fs.closeSync(fd); }
};
const replaceFile = (file, data) => {
  const tmp = tempName(file);
  try {
    reserveTemp(tmp, destMode(file));
    fs.writeFileSync(tmp, data);
    fs.renameSync(tmp, file);
  } finally { fs.rmSync(tmp, { force: true }); }
};
const refuseSymlinkDir = p => {
  let st; try { st = fs.lstatSync(p); } catch (e) { if (e.code === 'ENOENT') return; throw e; }
  if (st.isSymbolicLink()) throw new Error('refusing symlinked directory: ' + p);
};
function prep() { // clips -> JPEG frames once (stamp = size, mtime, fps); clips.json tells the page how many
  const todo = [], clips = {};
  for (const [id, c] of Object.entries(MAN.clips || {})) {
    if (typeof c !== 'object' || c === null || typeof c.file !== 'string' || !num(c.fps) || !vfOk(c.vf || '')
        || (c.from != null && !num(c.from)) || (c.to != null && !num(c.to)))
      throw new Error(`refusing unsafe manifest clip ${id}`);
    todo.push([id, c.file, String(c.fps), c.vf || '', c.from, c.to]);
  }
  for (const s of TL.shots) if (s.clip) todo.push(['s:' + s.id, s.clip, fps, '']);
  refuseSymlinkDir(DIR + '/.fk_cache');
  fs.mkdirSync(DIR + '/.fk_cache', { recursive: true });
  for (const [id, file, r, vf, from, to] of todo) { // from/to: seconds of the take kept (cut A..B)
    const d = `${DIR}/.fk_cache/clip_${id.replace(/\W/g, '_')}`, mp4 = filmFile(file), st = fs.statSync(mp4);
    refuseSymlinkDir(d);
    const cut = from == null && to == null ? []
      : ['-ss', String(from || 0), ...(to == null ? [] : ['-to', String(to)])];
    const stamp = `${st.size}:${st.mtimeMs}:${r}:${vf}` + (cut.length ? ':' + cut.join(' ') : '');
    if (!fs.existsSync(d) || !fs.existsSync(d + '.stamp') || fs.readFileSync(d + '.stamp', 'utf8') !== stamp) { // extract aside, then swap
      const tmp = tempName(d);
      try {
        fs.mkdirSync(tmp);
        cp.execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', mp4, ...cut, '-vf', 'fps=' + r + (vf ? ',' + vf : ''),
          '-q:v', '2',
          tmp + '/%05d.jpg']);
        fs.rmSync(d, { recursive: true, force: true }); fs.renameSync(tmp, d); replaceFile(d + '.stamp', stamp);
      } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
    }
    clips[id] = { n: fs.readdirSync(d).length, fps: r };
  }
  for (const [id, im] of Object.entries(MAN.images || {})) { // FK.plate blur copies; an object blur is used as is
    for (const sg of Array.isArray(im.blur) ? im.blur : []) {
      if (!num(sg) || /-/.test(String(sg).trim())) throw new Error(`refusing unsafe manifest blur sigma ${id}: ${JSON.stringify(sg)}`);
      const src = filmFile(im.file), st = fs.statSync(src), stamp = `${st.size}:${st.mtimeMs}:${sg}`;
      const out = `${DIR}/.fk_cache/blur/${id.replace(/\W/g, '_')}_b${sg}.jpg`;
      refuseSymlinkDir(path.dirname(out));
      fs.mkdirSync(path.dirname(out), { recursive: true });
      if (!fs.existsSync(out + '.stamp') || fs.readFileSync(out + '.stamp', 'utf8') !== stamp || !fs.existsSync(out)) {
        const vf = 'gblur=sigma=' + sg, tmp = tempName(out);
        try {
          reserveTemp(tmp, destMode(out));
          cp.execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', src, '-vf', vf, '-frames:v', '1', '-q:v', '2', tmp]);
          fs.renameSync(tmp, out); replaceFile(out + '.stamp', stamp);
        } finally { fs.rmSync(tmp, { force: true }); }
      }
    }
  }
  replaceFile(DIR + '/.fk_cache/clips.json', JSON.stringify(clips));
}
const server = () => {
  const roots = filmRoots(), realKit = fs.realpathSync(path.join(ROOT, 'filmkit'));
  return http.createServer((req, res) => {
    let u; try { u = decodeURIComponent(req.url.split('?')[0]); } catch { res.writeHead(400); return res.end(); }
    if (u === '/timeline.json') return res.end(timeline); // every worker reads the same snapshot as Node
    const f = path.join(u.startsWith('/filmkit/') ? ROOT : DIR, u);
    let real; try { real = fs.realpathSync(f); } catch { res.writeHead(404); return res.end(); }
    const ok = inside(real, realKit) || roots.some(r => inside(real, r));
    if (!ok || fs.statSync(real).isDirectory()) {
      res.writeHead(404); return res.end();
    }
    const type = { '.html': 'text/html', '.js': 'text/javascript' }[path.extname(real)] || 'application/octet-stream';
    res.writeHead(200, { 'Content-Type': type });
    fs.createReadStream(real).pipe(res);
  });
};
// --audit: page-side instrumentation. Records fillText/strokeText boxes and filled path/rect boxes on the
// main canvas (#c), in device pixels, so a text that leaves its card or the frame is caught with real font metrics.
// Card matching runs once per frame (window.__fkText.slice() flushes it) over every card filled that frame, so it
// never depends on draw order; a text taller than its card is flagged too, and a bad --times dies loudly, not silently.
// Ink coverage replays each frame without the non-wash, non-low-alpha draws that came after a text and compares only
// pixels inside that text's own glyph mask, so box touches, outlines, vignettes and grain are not mistaken for covers.
const auditInit = () => {
  const P = CanvasRenderingContext2D.prototype, S = new WeakMap(), ctxs = [];
  class Out extends Array { slice() { cardFlush(); return super.slice(); } }
  const out = new Out(); window.__fkText = out;
  const st = c => { let s = S.get(c); if (!s) { S.set(c, s = { cur: null, rect: false, boxes: [], pend: [], path: new Path2D(), clip: { list: [], box: null }, stack: [] }); ctxs.push(c); } return s; };
  const main = c => c && c.canvas && c.canvas.id === 'c';
  const tr = (M, x, y) => [M.a * x + M.c * y + M.e, M.b * x + M.d * y + M.f];
  const bbox = (M, x0, y0, x1, y1) => { const b = [1e9, 1e9, -1e9, -1e9];
    for (const [x, y] of [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) { const [px, py] = tr(M, x, y);
      b[0] = Math.min(b[0], px); b[1] = Math.min(b[1], py); b[2] = Math.max(b[2], px); b[3] = Math.max(b[3], py); } return b; };
  const add = (c, x, y) => { if (!main(c)) return; const s = st(c);
    if (!s.cur) s.cur = [x, y, x, y]; else { s.cur[0] = Math.min(s.cur[0], x); s.cur[1] = Math.min(s.cur[1], y); s.cur[2] = Math.max(s.cur[2], x); s.cur[3] = Math.max(s.cur[3], y); } };
  const wrap = (n, fn) => { const o = P[n]; P[n] = function (...a) { fn.call(this, ...a); return o.apply(this, a); }; };
  const repl = (n, fn) => { const o = P[n]; P[n] = function (...a) { return fn.apply(this, a) ? undefined : o.apply(this, a); }; };
  const scratch = document.createElement('canvas').getContext('2d');
  const inClips = (cl, x, y) => { for (const q of cl.list) if (!scratch.isPointInPath(q.p, x, y, q.r)) return false; return true; };
  const isect = (a, b) => !a ? b : !b ? a : [Math.max(a[0], b[0]), Math.max(a[1], b[1]), Math.min(a[2], b[2]), Math.min(a[3], b[3])];
  // ink audit state: every drawing op after a text can be replayed off to see what it actually changes on the glyphs
  let inkSeq = 0, inkOps = [], inkTexts = [], inkCards = [], inkReplay = false, inkSkip = null;
  const colorAlpha = st => {
    if (typeof st !== 'string') return 1;
    const s = st.trim().toLowerCase();
    if (s === 'transparent') return 0;
    const m = s.match(/^(?:rgba?|hsla?)\(([^)]*)\)$/);
    if (m) {
      const p = m[1].split(/[\s,\/]+/).filter(Boolean);
      const a = p.length >= 4 ? p[3] : 1, v = a.endsWith('%') ? parseFloat(a) / 100 : parseFloat(a);
      return Number.isFinite(v) ? v : 1;
    }
    if (/^#[0-9a-f]{8}$/.test(s)) return parseInt(s.slice(7, 9), 16) / 255;
    if (/^#[0-9a-f]{4}$/.test(s)) return parseInt(s[4], 16) / 15;
    return 1;
  };
  const gate = (c, kind, bb, style) => {
    if (!main(c)) return false;
    inkSeq++;
    const cw = c.canvas.width, ch = c.canvas.height;
    const area = bb ? Math.max(0, bb[2] - bb[0]) * Math.max(0, bb[3] - bb[1]) : 0;
    const alpha = c.globalAlpha * (style ? colorAlpha(style === 'stroke' ? c.strokeStyle : c.fillStyle) : 1);
    if (!inkReplay) inkOps.push({ seq: inkSeq, kind, bb, area, alpha, full: area >= cw * ch * .85 });
    return !!(inkSkip && inkSkip.has(inkSeq));
  };
  wrap('beginPath', function () { if (main(this)) { const s = st(this); s.cur = null; s.rect = false; s.path = new Path2D(); } });
  wrap('closePath', function () { if (main(this)) st(this).path.closePath(); });
  wrap('moveTo', function (x, y) { add(this, x, y); if (main(this)) { st(this).rect = false; st(this).path.moveTo(x, y); } });
  wrap('lineTo', function (x, y) { add(this, x, y); if (main(this)) { st(this).rect = false; st(this).path.lineTo(x, y); } });
  wrap('quadraticCurveTo', function (cx, cy, x, y) { add(this, cx, cy); add(this, x, y); if (main(this)) { st(this).rect = false; st(this).path.quadraticCurveTo(cx, cy, x, y); } });
  wrap('bezierCurveTo', function (a, b, c, d, x, y) { add(this, a, b); add(this, c, d); add(this, x, y); if (main(this)) { st(this).rect = false; st(this).path.bezierCurveTo(a, b, c, d, x, y); } });
  wrap('arc', function (x, y, r, ...rest) { add(this, x - r, y - r); add(this, x + r, y + r); if (main(this)) { st(this).rect = false; st(this).path.arc(x, y, r, ...rest); } });
  wrap('ellipse', function (x, y, rx, ry, ...rest) { add(this, x - rx, y - ry); add(this, x + rx, y + ry); if (main(this)) { st(this).rect = false; st(this).path.ellipse(x, y, rx, ry, ...rest); } });
  wrap('rect', function (x, y, w, h) { add(this, x, y); add(this, x + w, y + h); if (main(this)) { st(this).rect = true; st(this).path.rect(x, y, w, h); } });
  wrap('roundRect', function (x, y, w, h, ...rest) { add(this, x, y); add(this, x + w, y + h); if (main(this)) { st(this).rect = true; st(this).path.roundRect(x, y, w, h, ...rest); } });
  wrap('save', function () { if (main(this)) { const s = st(this); s.stack.push(s.clip); } });
  wrap('restore', function () { if (main(this)) { const s = st(this); if (s.stack.length) s.clip = s.stack.pop(); } });
  wrap('clip', function (...a) { if (!main(this)) return; const s = st(this), M = this.getTransform();
    const path = a[0] instanceof Path2D ? a[0] : s.path, rule = typeof a[0] === 'string' ? a[0] : (typeof a[1] === 'string' ? a[1] : 'nonzero');
    const p = new Path2D(); p.addPath(path, M);
    const pb = path === s.path && s.cur ? bbox(M, ...s.cur) : null;
    s.clip = { list: [...s.clip.list, { p, r: rule }], box: isect(s.clip.box, pb) }; });
  const card = c => typeof c.fillStyle === 'string' && c.globalAlpha > 0;   // gradients/patterns are light or texture, not a card
  repl('fill', function () {
    const s = main(this) && st(this), bb = s && s.cur ? bbox(this.getTransform(), ...s.cur) : null;
    const skip = gate(this, 'fill', bb, 'fill');
    if (skip) return true;
    if (s && s.cur && s.rect && card(this) && !inkReplay) {
      const q = { b: bb, n: s.boxes.length, cl: s.clip, seq: inkSeq };
      s.boxes.push(q); inkCards.push(q);
    }
    return false;
  });
  repl('stroke', function () {
    const s = main(this) && st(this), bb = s && s.cur ? bbox(this.getTransform(), ...s.cur) : null;
    return gate(this, 'stroke', bb, 'stroke');
  });
  repl('fillRect', function (x, y, w, h) {
    const s = main(this) && st(this), bb = s ? bbox(this.getTransform(), x, y, x + w, y + h) : null;
    const skip = gate(this, 'fillRect', bb, 'fill');
    if (skip) return true;
    if (s && card(this) && !inkReplay) {
      const q = { b: bb, n: s.boxes.length, cl: s.clip, seq: inkSeq };
      s.boxes.push(q); inkCards.push(q);
    }
    return false;
  });
  repl('strokeRect', function (x, y, w, h) {
    const bb = main(this) ? bbox(this.getTransform(), x, y, x + w, y + h) : null;
    return gate(this, 'strokeRect', bb, 'stroke');
  });
  repl('drawImage', function (img, ...a) {
    let x, y, w, h;
    if (a.length === 2) { x = a[0]; y = a[1]; w = img.naturalWidth || img.width || 0; h = img.naturalHeight || img.height || 0; }
    else if (a.length === 4) { x = a[0]; y = a[1]; w = a[2]; h = a[3]; }
    else { x = a[4]; y = a[5]; w = a[6]; h = a[7]; }
    const bb = main(this) ? bbox(this.getTransform(), x, y, x + w, y + h) : null;
    return gate(this, 'drawImage', bb, null);
  });
  repl('putImageData', function (im, dx, dy, ...a) {
    const w = a.length >= 4 ? a[2] : im.width, h = a.length >= 4 ? a[3] : im.height;
    const ox = a.length >= 4 ? dx + a[0] : dx, oy = a.length >= 4 ? dy + a[1] : dy;
    return gate(this, 'putImageData', [ox, oy, ox + w, oy + h], null);
  });
  const record = (c, text, x, y, maxW) => {
    const M = c.getTransform(), m = c.measureText(text), px = parseFloat((c.font.match(/(\d+(?:\.\d+)?)px/) || [])[1]) || 16;
    const tw = maxW != null ? Math.min(m.width, maxW) : m.width, asc = m.actualBoundingBoxAscent ?? px * .8, desc = m.actualBoundingBoxDescent ?? px * .2;
    let x0 = x; if (c.textAlign === 'center') x0 = x - tw / 2; else if (c.textAlign === 'right' || c.textAlign === 'end') x0 = x - tw;
    let y0 = y - asc; if (c.textBaseline === 'middle') y0 = y - (asc + desc) / 2; else if (c.textBaseline === 'top' || c.textBaseline === 'hanging') y0 = y;
    else if (c.textBaseline === 'bottom' || c.textBaseline === 'ideographic') y0 = y - (asc + desc);
    const scale = m.width ? tw / m.width : 1;
    const glyphs = bbox(M, x - m.actualBoundingBoxLeft * scale, y - asc, x + m.actualBoundingBoxRight * scale, y + desc);
    return { b: bbox(M, x0, y0, x0 + tw, y0 + asc + desc), glyphs, M, fs: px * Math.hypot(M.c, M.d) };   // fs: font size on the canvas
  };
  const take = function (text, x, y, maxW, seqNow, isStroke) {   // record a text now; its card is matched at the frame flush, draw order free
    const str = String(text); if (!main(this) || !str.trim() || this.globalAlpha === 0) return;
    const { b, glyphs, M, fs } = record(this, str, x, y, maxW), cw = this.canvas.width, ch = this.canvas.height, [ax, ay] = tr(M, x, y);
    const t = { b, glyphs, ax, ay, th: b[3] - b[1], fs, str, font: this.font, cw, ch, cl: st(this).clip, seq: seqNow,
      alpha: this.globalAlpha * colorAlpha(isStroke ? this.strokeStyle : this.fillStyle),
      ink: { x, y, maxW, font: this.font, textAlign: this.textAlign, textBaseline: this.textBaseline, direction: this.direction,
        M: [M.a, M.b, M.c, M.d, M.e, M.f], stroke: isStroke, lineWidth: this.lineWidth, lineJoin: this.lineJoin, lineCap: this.lineCap,
        letterSpacing: this.letterSpacing, wordSpacing: this.wordSpacing, fontKerning: this.fontKerning } };
    st(this).pend.push(t);
    inkTexts.push(t);
    return t;
  };
  const origText = { fillText: P.fillText, strokeText: P.strokeText };
  for (const n of ['fillText', 'strokeText']) { const o = origText[n]; P[n] = function (text, x, y, ...r) {
    if (!main(this)) return o.call(this, text, x, y, ...r);
    inkSeq++;
    const seqNow = inkSeq, rec = record(this, String(text), x, y, r[0]);
    if (!inkReplay) inkOps.push({ seq: seqNow, kind: 'text', bb: rec.b, area: 0, alpha: this.globalAlpha, full: false });
    if (inkSkip && inkSkip.has(seqNow)) return;
    const t = !inkReplay && take.call(this, text, x, y, r[0], seqNow, n === 'strokeText');
    const m = t && !probing && t.alpha === 1 && t.b[0] >= 0 && t.b[1] >= 0 && t.b[2] <= t.cw && t.b[3] <= t.ch && glyphMask(t);
    const pixels = () => this.getImageData(m.x, m.y, m.w, m.h).data;
    const before = m && pixels();
    o.call(this, text, x, y, ...r);
    if (m) t.contrast = lowContrast(t, m, before, pixels());
  }; }
  const cr = P.clearRect; P.clearRect = function (...a) {
    const s = main(this) && st(this);
    if (s && a[0] <= 0 && a[1] <= 0 && a[2] >= this.canvas.width && a[3] >= this.canvas.height) {
      if (inkReplay) inkSeq = 0;
      else { s.boxes = []; s.pend = []; s.cur = null; s.rect = false; inkSeq = 0; inkOps = []; inkTexts = []; inkCards = []; }
    }
    return cr.apply(this, a);
  };
  const cardFlush = () => {   // every card filled this frame competes for each text's anchor, in fill order, no recency window
    for (const c of ctxs) { const s = st(c), pad = 1.5, pend = s.pend; s.pend = [];
      const vis = [];
      for (const t of pend) { const cw = t.cw, ch = t.ch, th = t.th, b = t.b, cb = t.cl.box;
        if (cb && (b[2] <= cb[0] || b[0] >= cb[2] || b[3] <= cb[1] || b[1] >= cb[3])) continue;
        vis.push(t);
        let box = null, face = null;
        for (const q of s.boxes) {
          let B = q.b; const qb = q.cl.box;
          if (qb) { B = [Math.max(B[0], qb[0]), Math.max(B[1], qb[1]), Math.min(B[2], qb[2]), Math.min(B[3], qb[3])]; if (B[2] <= B[0] || B[3] <= B[1]) continue; }
          const bw = B[2] - B[0], bh = B[3] - B[1], inb = (px, py) => px >= B[0] && px <= B[2] && py >= B[1] && py <= B[3];
          if (bw > cw * .92 && bh > ch * .92) continue;
          if (q.cl.box && (q.b[0] < q.cl.box[0] || q.b[1] < q.cl.box[1] || q.b[2] > q.cl.box[2] || q.b[3] > q.cl.box[3])) continue;
          if (!inb(t.ax, t.ay) || !inClips(q.cl, t.ax, t.ay)) continue;
          if (bw < Math.max(8, th * .7) || bh < 8) continue;
          // The last fill large enough for the line is the visible face over a border or shadow.
          if (bw >= b[2] - b[0] && bh >= th) face = q;
          if (!box || bw * bh >= (box.b[2] - box.b[0]) * (box.b[3] - box.b[1])) box = { b: B }; }
        const hit = (kind, need, have, at) => out.push({ kind, text: t.str.slice(0, 80), font: t.font, need: Math.round(need), have: kind === 'under 11 px on a 390 px wide screen' ? Math.round(have * 10) / 10 : Math.round(have), at: at.map(Math.round), cw, ch });
        const before = out.length;
        if (box && (b[0] < box.b[0] - pad || b[2] > box.b[2] + pad)) hit('wider than its box', b[2] - b[0], box.b[2] - box.b[0], box.b);
        if (box && (b[1] < box.b[1] - pad || b[3] > box.b[3] + pad)) hit('taller than its box', b[3] - b[1], box.b[3] - box.b[1], box.b);
        if (face && out.length === before) {
          const [l, top, r, bottom] = t.glyphs;
          const [x0, y0, x1, y1] = face.b;
          const gap = Math.min(l - x0, top - y0, x1 - r, y1 - bottom);
          // A curved clip can cut the card even when its bounding box contains it.
          if (r > l && bottom > top && gap < .5 &&
              [x0, x1].every(x => inClips(face.cl, x, y0) && inClips(face.cl, x, y1)))
            hit('touches or crosses its box edge', 1, gap, face.b);
        }
        if (b[0] < -pad || b[1] < -pad || b[2] > cw + pad || b[3] > ch + pad) hit('off frame', b[2] - b[0], cw, b);
        const px390 = cw > 0 ? t.fs * 390 / cw : 0;   // font size, not glyph ink: "sure" and "SURE" read alike   // caption or label text under 11 px on a 390 px wide screen does not read on a phone
        if (px390 < 11) hit('under 11 px on a 390 px wide screen', 11, px390, b);
      }
       for (let i = 0; i < vis.length; i++) for (let j = i + 1; j < vis.length; j++) {
         const a = vis[i], z = vis[j];
         if (a.str === z.str) continue;   // stroke+fill (or a shadow pass) of the same text
         const ix = Math.min(a.b[2], z.b[2]) - Math.max(a.b[0], z.b[0]), iy = Math.min(a.b[3], z.b[3]) - Math.max(a.b[1], z.b[1]);
         const ar = ix * iy, aa = (a.b[2] - a.b[0]) * (a.b[3] - a.b[1]), za = (z.b[2] - z.b[0]) * (z.b[3] - z.b[1]);
         if (ix > 2 && iy > 2 && ar > 0.25 * Math.min(aa, za)) out.push({ kind: 'overlaps another text', text: (a.str.slice(0, 40) + ' | ' + z.str.slice(0, 40)).slice(0, 80), font: a.font, need: Math.round(ar), have: 0, at: [Math.round(a.b[0]), Math.round(a.b[1]), Math.round(z.b[0]), Math.round(z.b[1])], cw: a.cw, ch: a.ch });
       }
       for (const t of vis) out.push({ kind: '', text: t.str.slice(0, 80), font: t.font, need: 0, have: t.fs, at: [Math.round(t.b[0]), Math.round(t.b[1]), Math.round(t.b[2]), Math.round(t.b[3])], cw: t.cw, ch: t.ch });
       s.boxes = [];
    }
  };
  window.__fkInkReset = () => {
    inkSeq = 0; inkOps = []; inkTexts = []; inkCards = []; inkReplay = false; inkSkip = null;
    for (const c of ctxs) { const s = st(c); s.boxes = []; s.pend = []; s.cur = null; s.rect = false; }
  };
  const maskCanvas = document.createElement('canvas'), maskCtx = maskCanvas.getContext('2d', { willReadFrequently: true });
  const glyphMask = t => {
    const bx = Math.max(0, Math.floor(t.b[0])), by = Math.max(0, Math.floor(t.b[1]));
    const ex = Math.min(t.cw, Math.ceil(t.b[2])), ey = Math.min(t.ch, Math.ceil(t.b[3]));
    const w = ex - bx, h = ey - by; if (w <= 0 || h <= 0) return null;
    maskCanvas.width = w; maskCanvas.height = h;
    const x = maskCtx, I = t.ink;
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, w, h);
    x.setTransform(I.M[0], I.M[1], I.M[2], I.M[3], I.M[4] - bx, I.M[5] - by);
    x.font = I.font; x.textAlign = I.textAlign; x.textBaseline = I.textBaseline;
    if (I.direction) x.direction = I.direction;
    for (const k of ['letterSpacing', 'wordSpacing', 'fontKerning']) if (I[k] != null) try { x[k] = I[k]; } catch {}
    x.fillStyle = '#fff'; x.strokeStyle = '#fff'; x.lineWidth = I.lineWidth; x.lineJoin = I.lineJoin; x.lineCap = I.lineCap;
    if (I.stroke) x.strokeText(t.str, I.x, I.y, I.maxW ?? undefined);
    else x.fillText(t.str, I.x, I.y, I.maxW ?? undefined);
    const d = x.getImageData(0, 0, w, h).data, bits = new Uint8Array(w * h);
    let count = 0;
    for (let i = 0; i < bits.length; i++) if (d[i * 4 + 3] >= 64) { bits[i] = d[i * 4 + 3]; count++; }
    return { x: bx, y: by, w, h, bits, count };
  };
  // Measure the solid interiors of glyphs, excluding antialiased edges.
  const linear = Array.from({ length: 256 }, (_, i) => {
    const v = i / 255;
    return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
  });
  const luminance = (p, i) => .2126 * linear[p[i]] + .7152 * linear[p[i + 1]] + .0722 * linear[p[i + 2]];
  const lowContrast = (t, m, before, after) => {
    const ratios = [];
    for (let k = 0; k < m.bits.length; k++) {
      if (m.bits[k] < 250) continue;
      const i = 4 * k;
      if (before[i + 3] !== 255 || !inClips(t.cl, m.x + k % m.w + .5, m.y + Math.floor(k / m.w) + .5)) return;
      const a = luminance(before, i), b = luminance(after, i);
      ratios.push((Math.max(a, b) + .05) / (Math.min(a, b) + .05));
    }
    if (ratios.length < 8) return;
    ratios.sort((a, b) => a - b);
    const ratio = ratios[Math.floor(ratios.length / 2)];
    // 18 pt regular or 14 pt bold on the same 390 px screen as the size check.
    const bold = /\b(bold|[789]00)\b/.test(t.font);
    const need = t.fs * 390 / t.cw >= (bold ? 14 : 18) * 4 / 3 ? 2.5 : 3;
    if (ratio < need) return { need, have: +ratio.toFixed(2) };
  };
  let probing = false;
  window.__fkInkAudit = (T, adjacent) => {
    const ctx = ctxs.find(main); if (!ctx || !inkTexts.length) return;
    const cw = ctx.canvas.width, ch = ctx.canvas.height;
    const hitBox = (a, b, m) => a && b && a[0] < b[2] + m && a[2] > b[0] - m && a[1] < b[3] + m && a[3] > b[1] - m;
    const cands = [];
    for (const t of inkTexts) {
      if (!t.str.trim()) continue;
      if (t.cl && (!inClips(t.cl, t.ax, t.ay) || (t.cl.box && (t.b[2] <= t.cl.box[0] || t.b[0] >= t.cl.box[2] || t.b[3] <= t.cl.box[1] || t.b[1] >= t.cl.box[3])))) continue;
      let own = null;
      for (const q of inkCards) {
        let B = q.b; const qb = q.cl.box;
        if (qb) { B = [Math.max(B[0], qb[0]), Math.max(B[1], qb[1]), Math.min(B[2], qb[2]), Math.min(B[3], qb[3])]; if (B[2] <= B[0] || B[3] <= B[1]) continue; }
        const bw = B[2] - B[0], bh = B[3] - B[1];
        if (bw > cw * .92 && bh > ch * .92) continue;
        if (t.ax < B[0] || t.ax > B[2] || t.ay < B[1] || t.ay > B[3] || !inClips(q.cl, t.ax, t.ay)) continue;
        if (bw < Math.max(8, t.th * .7) || bh < 8) continue;
        if (!own || bw * bh >= (own.B[2] - own.B[0]) * (own.B[3] - own.B[1])) own = { B, seq: q.seq };
      }
      const later = inkOps.filter(o => o.seq > t.seq && o.kind !== 'text' && o.seq !== (own && own.seq)
        && o.alpha >= 0.25 && !o.full && o.area > 4 && hitBox(o.bb, t.b, 2));
      if (later.length) cands.push({ t, later });
    }
    const full = cands.length && ctx.getImageData(0, 0, cw, ch).data;
    const sampledTexts = inkTexts;
    let nearby;
    const peersOf = t => {
      if (!nearby) {
        const count = out.length;
        window.__fkInkReset();
        probing = true;
        try { window.FK.renderT(adjacent); } finally { probing = false; }
        nearby = inkTexts;
        out.length = count;
      }
      return nearby.filter(q => q.str === t.str && q.font === t.font && q.ink.stroke === t.ink.stroke);
    };
    for (const t of sampledTexts) {
      if (!t.contrast) continue;
      if (adjacent != null && !peersOf(t).some(q => q.alpha === t.alpha && q.b.every((v, i) => Math.abs(v - t.b[i]) < .5))) continue;
      out.push({ kind: 'low contrast', text: t.str.slice(0, 80), font: t.font, ...t.contrast, at: t.b.map(Math.round), cw, ch });
    }
    for (const { t, later } of cands) {
      const m = glyphMask(t); if (!m || m.count < 8) continue;
      const skip = new Set(later.map(o => o.seq));
      inkReplay = true; inkSkip = skip; inkSeq = 0;
      try { window.FK.renderT(T); } finally { inkReplay = false; inkSkip = null; }
      const base = ctx.getImageData(m.x, m.y, m.w, m.h).data;
      let changed = 0;
      for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) {
        const k = y * m.w + x; if (!m.bits[k]) continue;
        const fi = ((m.y + y) * cw + (m.x + x)) * 4, bi = k * 4;
        const d = Math.abs(full[fi] - base[bi]) + Math.abs(full[fi + 1] - base[bi + 1]) + Math.abs(full[fi + 2] - base[bi + 2]);
        if (d > 24) changed++;
      }
      if (changed / m.count >= 0.05) {
        // Static translucent labels still need coverage checks. Probe once per frame,
        // keeping layout findings from the requested time only.
        if (adjacent != null && t.alpha < 1 && later.every(o => o.alpha < 1)) {
          const matches = q => q.str === t.str && q.font === t.font && q.ink.stroke === t.ink.stroke;
          const peers = peersOf(t);
          if (peers.length === 1 && sampledTexts.filter(matches).length === 1 && peers[0].alpha !== t.alpha) continue;
        }
        out.push({ kind: 'covered by a later drawing', text: t.str.slice(0, 80), font: t.font,
          need: Math.round(100 * changed / m.count), have: 0,
          at: [Math.round(t.b[0]), Math.round(t.b[1]), Math.round(t.b[2]), Math.round(t.b[3])], cw, ch });
      }
    }
  };
};
const FFMPEG = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
  '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' + (A.grade ? ',' + A.grade : ''),
  '-c:v', 'libx264', ...(A.x264 || '-crf 16 -preset fast').split(/ +/).filter(Boolean),
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-r', String(fps)];
const b64 = d => Buffer.from(d.split(',')[1], 'base64');
async function* frames(page, f0, f1) {
  await page.evaluate(([a, b]) => FK.load(a, b), [f0 / fps, f1 / fps]);
  for (let k = f0; k <= f1; k++) yield b64(await page.evaluate(([k, q]) => FK.jpeg(k, q), [k, q]));
}
// Feed the same JPEG stream to one temporal filter chain and one x264 encoder for any worker split.
async function encode(source, outFile) {
  const tmpOut = tempName(outFile), outMode = destMode(outFile);
  let ff;
  try { reserveTemp(tmpOut, outMode); ff = cp.spawn('ffmpeg', [...FFMPEG, tmpOut], { stdio: ['pipe', 'inherit', 'inherit'] }); }
  catch (e) { fs.rmSync(tmpOut, { force: true }); throw e; }
  const closed = new Promise((resolve, reject) => { ff.on('error', reject); ff.on('close', resolve); });
  // Keep a failed encoder from emitting an unhandled pipe error while a frame is being rendered.
  let pipeError; ff.stdin.on('error', e => { pipeError = e; });
  const dead = closed.then(c => { throw new Error('ffmpeg exited ' + c); });   // only awaited while writing: an early exit must not hang a drain wait
  dead.catch(() => {});
  try {
    try {
      for await (const buf of source) {
        if (pipeError) throw pipeError;
        if (!ff.stdin.write(buf)) await Promise.race([new Promise(resolve => ff.stdin.once('drain', resolve)), dead]);
      }
    } catch (e) { ff.kill('SIGKILL'); await closed; throw e; }   // no orphan encoder, no half file under a deleted tmp dir
    ff.stdin.end();
    const code = await closed;
    if (code !== 0) throw new Error('ffmpeg exited ' + code);
    fs.chmodSync(tmpOut, outMode);
    fs.renameSync(tmpOut, outFile);   // replace a planted output symlink instead of following it
  } finally { fs.rmSync(tmpOut, { force: true }); }
}
(async () => {
  const jobs = +(A.jobs || 1), chunk = +(A.chunk || 30);
  if (!Number.isInteger(jobs) || jobs < 1 || !Number.isInteger(chunk) || chunk < 1) throw new Error('jobs and chunk must be positive integers');
  const pool = A.out && jobs > 1 && A.from === undefined && A.to === undefined;
  if (A.prep || pool || !A.out || !fs.existsSync(DIR + '/.fk_cache/clips.json')) prep();
  if (A.prep) return;
  const { chromium } = require(process.env.PW || 'playwright'), srv = server();
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const chrome = process.env.CHROME || (fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined);
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-gpu'] });
  async function initPage(page) {
    page.on('console', m => m.type() === 'error' && console.error('[page]', m.text()));
    await page.goto(`http://127.0.0.1:${srv.address().port}/filmkit/canvas/page.html`);
    await page.evaluate(([s, k, shot]) => { FK.lock = k; return FK.init({ scale: s, shot }); },
      [scale, !!A.lock, A.shot === true ? undefined : A.shot]);
  }
  try {
    if (pool) {
      const start = process.hrtime(), tmp = fs.mkdtempSync(os.tmpdir() + '/fkr-');
      try {
        const chunks = [];
        for (let f = 0; f < total; f += chunk) chunks.push([f, Math.min(f + chunk - 1, total - 1)]);
        let next = 0, failed = false;
        const results = await Promise.allSettled(Array.from({ length: jobs }, async () => {
          const context = await browser.newContext();
          try {
            const page = await context.newPage(); await initPage(page);
            while (!failed) {
              const i = next++; if (i >= chunks.length) break;
              const [first, last] = chunks[i];
              let k = first;
              for await (const buf of frames(page, first, last)) fs.writeFileSync(`${tmp}/${k++}.jpg`, buf);
            }
          } catch (e) { failed = true; throw e; } finally { await context.close(); }
        }));
        const failure = results.find(r => r.status === 'rejected');
        if (failure) throw failure.reason;
        function* orderedFrames() {
          for (let k = 0; k < total; k++) yield fs.readFileSync(`${tmp}/${k}.jpg`);
        }
        await encode(orderedFrames(), A.out);
        const n = cp.execFileSync('ffprobe', ['-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
          'stream=nb_read_packets', '-of', 'csv=p=0', A.out], { encoding: 'utf8' }).trim().replace(/,$/, '');
        if (n !== String(total)) throw new Error(`FRAME COUNT MISMATCH: expected ${total}, got ${n}`);
        console.log(`ok: ${n} frames, as expected`);
        const [s, ns] = process.hrtime(start), seconds = s + ns / 1e9;
        console.error(`${seconds.toFixed(1)} seconds, ${(total / seconds).toFixed(1)} frames/s`);
      } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
      return;
    }
    const page = await browser.newPage();
    if (A.audit) await page.addInitScript(auditInit);
    await initPage(page);
    if (A.audit) {
      const sampled = TL.shots.flatMap(s => { const n = Math.max(8, Math.ceil((s.end - s.start) / 2));
        return Array.from({ length: n }, (_, i) => s.start + (s.end - s.start) * (i + .5) / n); });
      let given = null;
      if (A.times !== undefined) { given = String(A.times).split(',');
        const local = A.shot && A.shot !== true, lone = local ? (TL.shots.find(s => s.id === A.shot) || { start: 0, end: 60 }) : null, lim = local ? lone.end - lone.start : duration;
        for (const s of given) { const t = Number(s);
          if (!s.trim() || !Number.isFinite(t) || t < 0 || t > lim) throw new Error(`bad --times value: ${JSON.stringify(s)}`); } given = given.map(Number); }
      const times = (given || [...sampled, ...(TL.cues ? Object.values(TL.cues) : [])]
        .filter(t => Number.isFinite(t) && t >= 0 && t <= duration)).sort((a, b) => a - b).map(t => frameAt(t) / fps);
      await page.evaluate(([a, b]) => FK.load(a, b), [Math.min(...times), Math.max(...times)]);
      const seen = new Set(), rows = [];
      const samples = [];
      for (const T of times) {
        const sh = TL.shots.find(s => T >= s.start - 1e-9 && T < s.end) || TL.shots[TL.shots.length - 1];
        const adjacent = [T - 1 / fps, T + 1 / fps].find(t => t >= sh.start && t < sh.end);
        const raw = await page.evaluate(([T, adjacent]) => { window.__fkText.length = 0; window.__fkInkReset(); FK.renderT(T); window.__fkText.slice(); window.__fkInkAudit(T, adjacent); return [...window.__fkText]; }, [T, adjacent]);
        samples.push({ T, sh: sh.id, hits: raw.filter(h => h.kind), pres: raw.filter(h => !h.kind) });
      }
      const zeroSize = h => h.kind !== 'overlaps another text' && h.kind !== 'covered by a later drawing' && ((h.have === 0 && h.kind !== 'touches or crosses its box edge') || h.at[0] === h.at[2] || h.at[1] === h.at[3]);
      const parts = h => h.kind === 'overlaps another text' ? h.text.split(' | ') : [h.text];
      const sameText = (q, p) => q.slice(0, 40) === p.slice(0, 40);
      for (let i = 0; i < samples.length; i++) {
        const { T, sh, hits } = samples[i];
        for (const h of hits) {
          if (zeroSize(h)) continue;   // a zero-size pop-in is never a finding on its own
          const later = samples.slice(i + 1).filter(s => s.sh === sh && s.T > T);
          const settles = later.some(s => s.pres.some(p => parts(h).some(q => sameText(q, p.text))) && !s.hits.some(x => parts(x).some(p => parts(h).some(q => sameText(q, p)))));
          if (settles) continue;   // entrance transient: the text reads fine once settled
          const key = [sh, h.kind, h.text, h.need, h.have].join('|');
          if (seen.has(key)) continue; seen.add(key); rows.push({ shot: sh, t: T, ...h });
        }
      }
      for (const r of rows) { const det = r.kind === 'touches or crosses its box edge' ? `(${r.have}px clearance)` :
        r.kind === 'low contrast' ? `${r.have}:1 below ${r.need}:1` :
        r.kind === 'under 11 px on a 390 px wide screen' ? `renders ${r.have}px of ${r.need}px` : r.kind === 'covered by a later drawing' ? `${r.need}% of its glyph pixels` : `(${r.need}px ${r.kind === 'off frame' ? `in ${r.have}px frame` : `in ${r.have}px box`})`;
        console.log(`${r.shot} @${r.t.toFixed(2)}s: text "${r.text}" ${r.kind} ${det} at ${r.at.join(',')} [${r.font}]`); }
      if (rows.length) console.log(`${rows.length} finding(s)`);
      process.exitCode = rows.length ? 1 : 0;
    } else if (A.still) {
      const k = frameAt(A.t || 0), T = k / fps;
      await page.evaluate(T => FK.load(T, T), T);
      replaceFile(A.still, b64(await page.evaluate(([k, q]) => FK.jpeg(k, q), [k, q])));
    } else if (A.sheet) {
      const a = parseFloat(A.from || 0), b = parseFloat(A.to || duration), n = parseInt(A.n || 6);
      const requested = A.times ? A.times.split(',').map(Number)
        : (n <= 1 ? [a] : [...Array(n).keys()].map(i => a + (i * (b - a)) / (n - 1)));
      const times = requested.map(t => frameAt(t) / fps);
      await page.evaluate(([a, b]) => FK.load(a, b), [Math.min(...times), Math.max(...times)]);
      replaceFile(A.sheet, b64(await page.evaluate(([t, c]) => FK.sheet(t, c), [times, +(A.cols || 3)])));
    } else if (A.out) {
      const f0 = Math.max(0, +(A.from || 0)), f1 = Math.min(+(A.to ?? 1e9), total - 1), t0 = process.hrtime();
      await encode(frames(page, f0, f1), A.out);
      const [s, ns] = process.hrtime(t0);
      console.error(`frames ${f1 - f0 + 1} ${((s * 1e3 + ns / 1e6) / (f1 - f0 + 1)).toFixed(1)} ms/frame`);
    } else throw new Error('need --still, --sheet, --out or --prep');
  } finally { await browser.close(); srv.close(); }
})().catch(e => { console.error(e && e.message ? e.message.split('\n')[0] : e); process.exit(1); });
