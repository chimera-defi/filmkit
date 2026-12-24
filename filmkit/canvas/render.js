// node render.js --project DIR (--still out.jpg --t SEC | --sheet out.jpg (--from S --to S --n 6 | --times a,b)
//   [--cols 3] | --out chunk.mp4 --from F --to F | --prep) [--scale 1] [--q .95] [--lock] [--shot ID]
//   --lock: camera and clip moves off (evidence stills). --shot ID: that shot alone (shots/ID.js if it is not in the
//   timeline; --t / --times are then shot-local).  Playwright: $PW, browser: $CHROME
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
const duration = timelineDuration(TL);
const total = Math.max(duration > 0 ? 1 : 0, ~~(duration * fps + 0.5));
// A shot-local preview can refer to a script outside the film.
const last = A.shot && A.shot !== true ? Infinity : total - 1;
const frameAt = t => Math.max(0, Math.min(last, Math.round(t * fps)));
const inside = (f, root) => {
  const r = path.relative(root, f);
  return r && !r.startsWith('..') && !path.isAbsolute(r);
};
// make.py links build/{lib,shots,scenes,assets} back into the film's own folder: those targets count as the film.
const filmRoots = () => {
  const root = fs.realpathSync(DIR), roots = [root];
  for (const e of fs.readdirSync(root, { withFileTypes: true })) {
    if (!e.isSymbolicLink()) continue;
    let real; try { real = fs.realpathSync(path.join(root, e.name)); } catch { continue; }
    if (inside(real, path.dirname(root))) roots.push(real);
  }
  return roots;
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
const replaceFile = (file, data) => {
  const tmp = tempName(file);
  try { fs.writeFileSync(tmp, data); fs.renameSync(tmp, file); }
  finally { fs.rmSync(tmp, { force: true }); }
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
    if (!fs.existsSync(d + '.stamp') || fs.readFileSync(d + '.stamp', 'utf8') !== stamp) { // extract aside, then swap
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
  const tmpOut = tempName(outFile);
  const ff = cp.spawn('ffmpeg', [...FFMPEG, tmpOut], { stdio: ['pipe', 'inherit', 'inherit'] });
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
    const page = await browser.newPage(); await initPage(page);
    if (A.still) {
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
})().catch(e => { console.error(e); process.exit(1); });
