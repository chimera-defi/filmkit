// node render.js --project DIR (--still out.jpg --t SEC | --sheet out.jpg (--from S --to S --n 6 | --times a,b)
//   [--cols 3] | --out chunk.mp4 --from F --to F | --prep) [--scale 1] [--q .95] [--lock] [--shot ID]
//   --lock: camera and clip moves off (evidence stills). --shot ID: that shot alone (shots/ID.js if it is not in the
//   timeline; --t / --times are then shot-local).  Playwright: $PW, browser: $CHROME
const path = require('path'), fs = require('fs'), http = require('http'), cp = require('child_process');
const A = {};
for (let i = 2; i < process.argv.length; i++) {
  const nx = process.argv[i + 1], k = process.argv[i].slice(2);
  A[k] = nx === undefined || nx.startsWith('--') ? true : process.argv[++i];
}
const ROOT = path.resolve(__dirname, '../..'), DIR = path.resolve(A.project || '.');
const TL = JSON.parse(fs.readFileSync(DIR + '/timeline.json'));
const MAN = fs.existsSync(DIR + '/manifest.json') ? JSON.parse(fs.readFileSync(DIR + '/manifest.json')) : {};
const scale = parseFloat(A.scale || 1), q = parseFloat(A.q || 0.95), fps = TL.fps;
function prep() { // clips -> JPEG frames once (stamp = size, mtime, fps); clips.json tells the page how many
  const todo = Object.entries(MAN.clips || {}).map(([id, c]) => [id, c.file, c.fps, c.vf || '', c.from, c.to]),
    clips = {};
  for (const s of TL.shots) if (s.clip) todo.push(['s:' + s.id, s.clip, fps, '']);
  fs.mkdirSync(DIR + '/.fk_cache', { recursive: true });
  for (const [id, file, r, vf, from, to] of todo) { // from/to: seconds of the take kept (cut A..B)
    const d = `${DIR}/.fk_cache/clip_${id.replace(/\W/g, '_')}`, mp4 = DIR + '/' + file, st = fs.statSync(mp4);
    const cut = from == null && to == null ? []
      : ['-ss', String(from || 0), ...(to == null ? [] : ['-to', String(to)])];
    const stamp = `${st.size}:${st.mtimeMs}:${r}:${vf}` + (cut.length ? ':' + cut.join(' ') : ''), tmp = d + '.tmp';
    if (!fs.existsSync(d + '.stamp') || fs.readFileSync(d + '.stamp', 'utf8') !== stamp) { // extract aside, then swap
      fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp);
      cp.execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', mp4, ...cut, '-vf', 'fps=' + r + (vf ? ',' + vf : ''),
        '-q:v', '2',
        tmp + '/%05d.jpg']);
      fs.rmSync(d, { recursive: true, force: true }); fs.renameSync(tmp, d); fs.writeFileSync(d + '.stamp', stamp);
    }
    clips[id] = { n: fs.readdirSync(d).length, fps: r };
  }
  for (const [id, im] of Object.entries(MAN.images || {})) { // FK.plate blur copies; an object blur is used as is
    for (const sg of Array.isArray(im.blur) ? im.blur : []) {
      const src = DIR + '/' + im.file, st = fs.statSync(src), stamp = `${st.size}:${st.mtimeMs}:${sg}`;
      const out = `${DIR}/.fk_cache/blur/${id.replace(/\W/g, '_')}_b${sg}.jpg`;
      fs.mkdirSync(path.dirname(out), { recursive: true });
      if (!fs.existsSync(out + '.stamp') || fs.readFileSync(out + '.stamp', 'utf8') !== stamp || !fs.existsSync(out)) {
        const vf = 'gblur=sigma=' + sg;
        cp.execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', src, '-vf', vf, '-frames:v', '1', '-q:v', '2',
          out + '.tmp.jpg']);
        fs.renameSync(out + '.tmp.jpg', out); fs.writeFileSync(out + '.stamp', stamp);
      }
    }
  }
  fs.writeFileSync(DIR + '/.fk_cache/clips.tmp', JSON.stringify(clips));
  fs.renameSync(DIR + '/.fk_cache/clips.tmp', DIR + '/.fk_cache/clips.json');
}
const server = () => http.createServer((req, res) => {
  let u; try { u = decodeURIComponent(req.url.split('?')[0]); } catch { res.writeHead(400); return res.end(); }
  const f = path.join(u.startsWith('/filmkit/') ? ROOT : DIR, u);
  const ok = f.startsWith(ROOT + '/filmkit/') || f.startsWith(DIR + '/');
  if (!ok || !fs.existsSync(f) || fs.statSync(f).isDirectory()) {
    res.writeHead(404); return res.end();
  }
  const type = { '.html': 'text/html', '.js': 'text/javascript' }[path.extname(f)] || 'application/octet-stream';
  res.writeHead(200, { 'Content-Type': type });
  fs.createReadStream(f).pipe(res);
});
const FFMPEG = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
  '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast',
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-r', String(fps)];
(async () => {
  // render.sh runs --prep once before its parallel chunks, so a chunk (--out) never rewrites the cache others read
  if (A.prep || !A.out || !fs.existsSync(DIR + '/.fk_cache/clips.json')) prep();
  if (A.prep) return;
  const { chromium } = require(process.env.PW || 'playwright'), srv = server();
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const chrome = process.env.CHROME || (fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined);
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-gpu'] });
  const page = await browser.newPage(), b64 = d => Buffer.from(d.split(',')[1], 'base64');
  page.on('console', m => m.type() === 'error' && console.error('[page]', m.text()));
  await page.goto(`http://127.0.0.1:${srv.address().port}/filmkit/canvas/page.html`);
  await page.evaluate(([s, k, shot]) => { FK.lock = k; return FK.init({ scale: s, shot }); },
    [scale, !!A.lock, A.shot === true ? undefined : A.shot]);
  try {
    if (A.still) {
      const T = +(A.t || 0); await page.evaluate(T => FK.load(T, T), T);
      fs.writeFileSync(A.still, b64(await page.evaluate(([k, q]) => FK.jpeg(k, q), [T * fps, q])));
    } else if (A.sheet) {
      const a = parseFloat(A.from || 0), b = parseFloat(A.to || TL.duration), n = parseInt(A.n || 6);
      const times = A.times ? A.times.split(',').map(Number)
        : [...Array(n).keys()].map(i => a + (i * (b - a)) / (n - 1));
      await page.evaluate(([a, b]) => FK.load(a, b), [Math.min(...times), Math.max(...times)]);
      fs.writeFileSync(A.sheet, b64(await page.evaluate(([t, c]) => FK.sheet(t, c), [times, +(A.cols || 3)])));
    } else if (A.out) {
      const f0 = +(A.from || 0), f1 = Math.min(+(A.to ?? 1e9), ~~(TL.duration * fps + 0.5) - 1), t0 = process.hrtime();
      await page.evaluate(([a, b]) => FK.load(a, b), [f0 / fps, f1 / fps]);
      const ff = cp.spawn('ffmpeg', [...FFMPEG, A.out], { stdio: ['pipe', 'inherit', 'inherit'] });
      for (let k = f0; k <= f1; k++) {
        const buf = b64(await page.evaluate(([k, q]) => FK.jpeg(k, q), [k, q]));
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      }
      const code = await new Promise(r => { ff.on('close', r); ff.stdin.end(); });
      if (code !== 0) throw new Error('ffmpeg exited ' + code);
      const [s, ns] = process.hrtime(t0);
      console.error(`frames ${f1 - f0 + 1} ${((s * 1e3 + ns / 1e6) / (f1 - f0 + 1)).toFixed(1)} ms/frame`);
    } else throw new Error('need --still, --sheet, --out or --prep');
  } finally { await browser.close(); srv.close(); }
})().catch(e => { console.error(e); process.exit(1); });
