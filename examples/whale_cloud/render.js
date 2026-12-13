// node examples/whale_cloud/render.js OUT.mp4 [fps] -- CLOUDLAB=/path/to/clone of lovisdotio/cloud-lab, PW=path to playwright
const http = require('http'), fs = require('fs'), path = require('path'), cp = require('child_process');
const [, , OUT, FPS = '24'] = process.argv, CL = process.env.CLOUDLAB, HERE = __dirname, T = 8;
if (!OUT || !CL) throw new Error('usage: CLOUDLAB=<cloud-lab clone> node render.js out.mp4 [fps]');
const mime = { '.html': 'text/html', '.mjs': 'text/javascript', '.js': 'text/javascript', '.glsl': 'text/plain', '.dat': 'application/octet-stream' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = u.startsWith('/cloudlab/') ? path.join(CL, u.slice(10)) : path.join(HERE, u === '/' ? 'index.html' : u);
  if (!f.startsWith(CL) && !f.startsWith(HERE) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f));
});
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const { chromium } = require(process.env.PW || 'playwright');
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 960, height: 540 } });
  p.on('pageerror', e => console.error('[page]', e));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready', null, { timeout: 120000 });
  const fps = +FPS, n = T * fps;
  const ff = cp.spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(r => ff.on('close', r));
  for (let i = 0; i < n; i++) { ff.stdin.write(Buffer.from(await p.evaluate(t => window.drawAt(t), i / fps), 'base64')); if (i % 24 === 0) console.log('frame', i, '/', n); }
  ff.stdin.end(); const code = await done; await b.close(); srv.close(); if (code) throw new Error('ffmpeg ' + code);
})().catch(e => { console.error(e); process.exit(1); });
