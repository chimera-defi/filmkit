// Whale breach over a Cloud Lab sky: three.js whale + spray composited on the WebGL cloud render.
//   CLOUDLAB=<clone of lovisdotio/cloud-lab> PW=<playwright path> [CHROME=<chrome binary>] node render.js out.mp4 [--w 1920 --h 1080 --fps 24 --workers 6]
//   node render.js --serve                                       prints a URL: the same scene as an interactive page (orbit, zoom, sun, section)
//   node render.js --stills 0.2,4,8 --dir DIR [--w 960 --h 540]      PNG stills at those seconds (fast look loop)
//   --spp N (film and stills): average N sky samples per frame; 1 shows the engine's dither at 1:1, 3 reduces it (still visible to a reviewer on a 1:1 crop)
// Time is a pure function of t, so frames split across workers. Cloud Lab is never vendored (no licence file).
const http = require('http'), fs = require('fs'), path = require('path'), cp = require('child_process');
const argv = process.argv.slice(2), opt = {}, pos = [];
for (let i = 0; i < argv.length; i++) argv[i].startsWith('--') ? (opt[argv[i].slice(2)] = argv[++i]) : pos.push(argv[i]);
const W = +(opt.w || 1920), H = +(opt.h || 1080), FPS = +(opt.fps || 24), SPP = +(opt.spp || 1), T = 10, CL = process.env.CLOUDLAB, HERE = __dirname;
const THREE = path.join(HERE, '../tools16/proj/lib/three');   // vendored three.js (MIT, LICENSE beside it)
if (!CL) throw new Error('set CLOUDLAB=<cloud-lab clone>');
const mime = { '.html': 'text/html', '.mjs': 'text/javascript', '.js': 'text/javascript', '.glsl': 'text/plain', '.dat': 'application/octet-stream' };
function serve() {
  const srv = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split('?')[0]);
    const [root, rel] = u.startsWith('/cloudlab/') ? [CL, u.slice(10)] : u.startsWith('/three/') ? [THREE, u.slice(7)] : [HERE, u === '/' ? 'index.html' : u], f = path.resolve(root, '.' + path.sep + rel);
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
  await p.goto(`http://127.0.0.1:${srv.address().port}/?w=${W}&h=${H}&spp=${SPP}&${extra}`); await p.waitForFunction('window.ready', null, { timeout: 180000 });
  return { p, close: async () => { await b.close(); srv.close(); } };
}
const save = (f, b64) => fs.writeFileSync(f, Buffer.from(b64, 'base64'));
(async () => {
  if (opt.worker) {                                         // child: frames [a,b) -> DIR/f%05d.jpg
    const [a, b] = opt.worker.split(',').map(Number), { p, close } = await open();
    for (let i = a; i < b; i++) save(path.join(opt.dir, `f${String(i).padStart(5, '0')}.jpg`), await p.evaluate(t => window.drawAt(t, 'jpeg'), i / FPS));
    return close();
  }
  if ('serve' in opt) { const srv = await serve(); console.log(`open http://127.0.0.1:${srv.address().port}/?live=1  (ctrl-c to stop)`); return; }
  if (opt.views) {                                          // live page at given views: [{yaw,pitch,zoom,sunB,sunE,t,slice}] (yaw/pitch offsets in rad from the film camera)
    const { p, close } = await open('live=1'); fs.mkdirSync(opt.dir, { recursive: true });
    for (const [i, v] of JSON.parse(fs.readFileSync(opt.views, 'utf8')).entries()) { save(path.join(opt.dir, `view_${i}.png`), await p.evaluate(v => window.live.shot(v), v)); console.log('view', i); }
    return close();
  }
  if (opt.stills) {
    const { p, close } = await open(); fs.mkdirSync(opt.dir, { recursive: true });
    for (const t of opt.stills.split(',')) { save(path.join(opt.dir, `still_${t}.png`), await p.evaluate(t => window.drawAt(t, 'png'), +t)); console.log('still', t); }
    if (opt.report) console.log(JSON.stringify(await p.evaluate(() => window.report())));
    return close();
  }
  const OUT = pos[0], N = Math.round(T * FPS), K = +(opt.workers || 6), dir = opt.dir || path.join(path.dirname(path.resolve(OUT)), 'frames_tmp');
  fs.mkdirSync(dir, { recursive: true });
  const per = Math.ceil(N / K), kids = [];
  for (let k = 0; k < K; k++) {
    const a = k * per, b = Math.min(N, a + per); if (a >= b) break;
    kids.push(new Promise((res, rej) => { const c = cp.spawn('node', [__filename, '--worker', `${a},${b}`, '--dir', dir, '--w', W, '--h', H, '--fps', FPS, '--spp', SPP], { stdio: 'inherit', env: process.env }); c.on('close', x => x ? rej(new Error('worker ' + k)) : res()); }));
  }
  await Promise.all(kids);
  cp.execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%05d.jpg'), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT]);
  console.log('wrote', OUT, '(frames kept in', dir + ')');
})().catch(e => { console.error(e); process.exit(1); });
