// Whale breach over a volumetric cloud sea (our own raymarcher, clouds.js): the film and the live page are the same scene (scene.js).
//   PW=<playwright path> [CHROME=<chrome binary>] node render.js out.mp4 [--w 1920 --h 1080 --fps 24 --workers 2 --spp 8]
//   node render.js --serve                                      prints a URL: the interactive page (orbit, pinch, sun)
//   node render.js --stills 0.2,4,8 --dir DIR [--w 960 --h 540]  PNG stills at those seconds (fast look loop); --report prints the framing gate
// Host budget: --workers 2, --nice 10 (children inherit), --timeout-min 90 (serve 120; 0 = none; put it before --serve) then workers are killed and it exits 1.
// --spp N: jittered cloud passes accumulated per frame. Time is a pure function of t, so frames split across workers.
const http = require('http'), fs = require('fs'), path = require('path'), cp = require('child_process');
const argv = process.argv.slice(2), opt = {}, pos = [];
for (let i = 0; i < argv.length; i++) {
  if (argv[i] === '--report') opt.report = true;
  else if (argv[i].startsWith('--')) opt[argv[i].slice(2)] = argv[++i];
  else pos.push(argv[i]);
}
const W = +(opt.w || 1920), H = +(opt.h || 1080), FPS = +(opt.fps || 24), SPP = +(opt.spp || 8), T = 14, HERE = __dirname;
if ('dur' in opt && +opt.dur !== T) {
  console.error('--dur must be 14 seconds to match the film clock');
  process.exit(1);
}
const THREE = path.join(HERE, '../tools16/proj/lib/three');   // vendored three.js (MIT, LICENSE beside it)
const mime = { '.html': 'text/html', '.css': 'text/css', '.mjs': 'text/javascript', '.js': 'text/javascript', '.glsl': 'text/plain', '.dat': 'application/octet-stream' };
function serve() {
  const srv = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split('?')[0]);
    const [root, rel] = u.startsWith('/three/') ? [THREE, u.slice(7)] : [HERE, u === '/' ? 'index.html' : u], f = path.resolve(root, '.' + path.sep + rel);
    if (!f.startsWith(path.resolve(root) + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f));
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r(srv)));
}
async function open(extra = '') {
  const srv = await serve(), { chromium } = require(process.env.PW || 'playwright');
  const b = await chromium.launch({ executablePath: process.env.CHROME || (fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined), args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => { console.error('[page]', e); process.exit(1); }); p.on('console', m => m.type() === 'error' && console.error('[console]', m.text()));
  await p.goto(`http://127.0.0.1:${srv.address().port}/?${extra || `film=1&w=${W}&h=${H}&spp=${SPP}`}`); await p.waitForFunction('window.ready', null, { timeout: 180000 });
  return { p, close: async () => { await b.close(); srv.close(); } };
}
if (!opt.worker) { try { const os = require('os'); os.setPriority(Math.max(os.getPriority(), +(opt.nice ?? 10))); } catch { /* nice is best effort */ }
  const min = +(opt['timeout-min'] ?? ('serve' in opt ? 120 : 90)), kids = global.KIDS = [];
  if (min > 0) setTimeout(() => { console.error(`timeout after ${min} min`); kids.forEach(c => c.kill()); process.exit(1); }, min * 60e3).unref?.(); }
function atomicWrite(file, data) {
  const tmp = file + '.' + process.pid + '.tmp';
  try {
    fs.writeFileSync(tmp, data);
    fs.renameSync(tmp, file);
  } finally {
    fs.rmSync(tmp, { force: true });
  }
}
const save = (file, b64) => atomicWrite(file, Buffer.from(b64, 'base64'));

// Bind each receipt to the exact JPEG so an interrupted settings change cannot bless old frames.
const signature = (i, bytes) => require('crypto').createHash('sha256')
  .update(JSON.stringify([i, W, H, FPS, SPP, T])).update(bytes).digest('hex');
async function reusable(p, file, i) {
  let bytes;
  try {
    bytes = fs.readFileSync(file);
    if (bytes.length < 4 || bytes.readUInt16BE(0) !== 0xffd8 ||
        bytes.readUInt16BE(bytes.length - 2) !== 0xffd9 ||
        fs.readFileSync(file + '.sha256', 'utf8') !== signature(i, bytes)) return false;
  } catch (err) {
    if (err.code === 'ENOENT') return false;
    throw err;
  }
  return p.evaluate(async ({ data, w, h }) => {
    const img = new Image();
    img.src = 'data:image/jpeg;base64,' + data;
    try { await img.decode(); } catch { return false; }
    return img.naturalWidth === w && img.naturalHeight === h;
  }, { data: bytes.toString('base64'), w: W, h: H });
}
(async () => {
  if (opt.worker) {                                         // child: frames [a,b) -> DIR/f%05d.jpg
    const [a, b] = opt.worker.split(',').map(Number), { p, close } = await open();
    try {
      for (let i = a; i < b; i++) {
        const file = path.join(opt.dir, `f${String(i).padStart(5, '0')}.jpg`);
        if (await reusable(p, file, i)) continue;
        const bytes = Buffer.from(await p.evaluate(t => window.drawAt(t, 'jpeg'), i / FPS), 'base64');
        atomicWrite(file, bytes);
        atomicWrite(file + '.sha256', signature(i, bytes));
      }
    } finally { await close(); }
    return;
  }
  if ('serve' in opt) { const srv = await serve(); console.log(`open http://127.0.0.1:${srv.address().port}/  (ctrl-c to stop)`); return; }
  if (opt.stills) {
    const { p, close } = await open(); fs.mkdirSync(opt.dir, { recursive: true });
    for (const t of opt.stills.split(',')) { save(path.join(opt.dir, `still_${t}.png`), await p.evaluate(t => window.drawAt(t, 'png'), +t)); console.log('still', t); }
    if (opt.report) console.log(JSON.stringify(await p.evaluate(() => window.report())));
    return close();
  }
  const OUT = pos[0], N = Math.round(T * FPS), K = ('workers' in opt ? Number(opt.workers) : 2), dir = opt.dir || path.join(path.dirname(path.resolve(OUT)), 'frames_tmp');
  if (!Number.isSafeInteger(K) || K < 1) throw new Error('--workers must be a positive integer');
  fs.mkdirSync(dir, { recursive: true });
  const per = Math.ceil(N / K), kids = [];
  for (let k = 0; k < K; k++) {
    const a = k * per, b = Math.min(N, a + per); if (a >= b) break;
    const c = cp.spawn('node', [__filename, '--worker', `${a},${b}`, '--dir', dir, '--w', W, '--h', H, '--fps', FPS, '--spp', SPP], { stdio: 'inherit', env: process.env });
    global.KIDS.push(c);
    kids.push(new Promise((resolve, reject) => {
      c.once('error', reject);
      c.once('close', (code, signal) => {
        if (code === 0 && signal === null) resolve();
        else reject(new Error(`worker ${k} failed (${signal ?? 'exit ' + code})`));
      });
    }));
  }
  try { await Promise.all(kids); }
  catch (err) { global.KIDS.forEach(c => c.kill()); throw err; }
  cp.execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%05d.jpg'), '-frames:v', String(N), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT]);
  const count = cp.execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-count_frames',
    '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', OUT], { encoding: 'utf8' }).trim();
  if (count !== String(N)) throw new Error(`expected ${N} frames in ${OUT}, got ${count || 'no video stream'}`);
  console.log('wrote', OUT, '(frames kept in', dir + ')');
})().catch(e => { console.error(e); process.exit(1); });
