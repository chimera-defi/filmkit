// node --test: cut 10 engine port. Pure: clipfx.n. Browser (skips without Playwright/Chrome): libs order, --shot, ax/ay, afterShot.
const test = require('node:test'), assert = require('node:assert');
const fs = require('fs'), os = require('os'), path = require('path'), cp = require('child_process');
global.window = {}; require('../filmkit/canvas/core.js'); const FK = window.FK;
FK.cyc = () => ({ frames: new Array(30) }); FK.W = 1920; FK.H = 1080;
require('../filmkit/helpers/clipfx.js');
const N = FK.clipfx.n;

test('clipfx.n: default rate 30, from, clamp, map, reverse play', () => {
  assert.equal(N('x', 0.5), 15); assert.equal(N('x', 0.5, { from: 4, rate: 12 }), 10); assert.equal(N('x', 9), 29);
  assert.equal(N('x', 0.1, { map: n => n * 2 }), 6);                       // map sees the clamped source frame
  assert.equal(N('x', 0.2, { from: 20, rate: -30 }), 14); assert.equal(N('x', 0.05, { from: 20, rate: -30 }), 18);
  assert.equal(N('x', 5, { from: 20, rate: -30 }), 0);                      // reverse play stops at frame 0
});

const FF = ['-y', '-v', 'error'], sh = (c, a) => cp.execFileSync(c, a, { stdio: ['ignore', 'pipe', 'inherit'] });
const rgb = f => sh('ffmpeg', ['-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-frames:v', '1', '-']);
let skip = false; try { sh('node', ['-e', "require(process.env.PW||'playwright')"]); } catch { skip = 'no Playwright (set PW)'; }
if (!fs.existsSync(process.env.CHROME || '/usr/bin/google-chrome')) skip = 'no Chrome (set CHROME)';

test('engine hooks and renderer flags', { skip }, () => {
  const D = fs.mkdtempSync(path.join(os.tmpdir(), 'fkport-')), w = (f, s) => { fs.mkdirSync(path.dirname(D + '/' + f), { recursive: true }); fs.writeFileSync(D + '/' + f, s); };
  sh('ffmpeg', [...FF, '-f', 'lavfi', '-i', 'color=c=0x3060c0:s=64x64', '-frames:v', '1', D + '/p.png']);
  sh('ffmpeg', [...FF, '-f', 'lavfi', '-i', 'testsrc2=s=320x180:r=30:d=4', '-pix_fmt', 'yuv420p', D + '/take.mp4']);
  w('timeline.json', JSON.stringify({ fps: 30, w: 320, h: 180, duration: 1, shots: [{ id: 'a', start: 0, end: 1, draw: 'shots/a.js', in: { type: 'cut' } }] }));
  w('manifest.json', JSON.stringify({ libs: ['lib/a.js', 'lib/b.js'], helpers: ['clipfx'], images: {
    spx: { file: 'p.png', ax: 16, ay: 48 }, sfr: { file: 'p.png', fx: 0.25, fy: 0.75 } },
  clips: { clip_x: { file: 'take.mp4', fps: 30, from: 1, to: 3 } } }));
  w('lib/a.js', 'window.ORD = ["a"];');
  w('lib/b.js', 'if (!FK.clipfx || !FK.W) throw new Error("helpers/init not ready"); ORD.push("b");' +
    'FK.afterShot = (g, s) => { window.CALLS = (window.CALLS || 0) + 1; g.fillStyle = `rgb(${window.CALLS * 40},0,0)`; g.fillRect(0, 0, 8, 8); };');
  w('shots/a.js', 'if (ORD.join() !== "a,b") throw new Error("libs order " + ORD);\nFK.shot({ id: "a", assets: [], draw(g) { g.fillStyle = "#0a0"; g.fillRect(0, 0, 320, 180); } });');
  const draw = (id, id2) => `FK.shot({ id: "${id}", assets: ["${id2}"], draw(g) { g.fillStyle = "#222"; g.fillRect(0, 0, 320, 180);
    g.fillStyle = "#0a0"; g.fillRect(0, 0, 8, 8); FK.sprite(g, "${id2}", 100, 100, { s: 1 }); FK.sprite(g, "${id2}", 200, 100, { s: 2, rot: 0.3 }); } });`;
  w('shots/s_px.js', draw('s_px', 'spx')); w('shots/s_fr.js', draw('s_fr', 'sfr'));
  const run = (...a) => sh('node', [path.join(__dirname, '../filmkit/canvas/render.js'), '--project', D, ...a]);
  run('--still', D + '/a.jpg', '--t', '0.5');                              // timeline shot: hook once, libs in order
  const once = b => assert.ok(b[0] > 25 && b[0] < 55, 'afterShot ran exactly once (red 40 per call, jpeg): ' + b[0]);
  once(rgb(D + '/a.jpg'));
  run('--still', D + '/px.jpg', '--shot', 's_px', '--t', '0.2'); run('--still', D + '/fr.jpg', '--shot', 's_fr', '--t', '3');
  const px = rgb(D + '/px.jpg'), fr = rgb(D + '/fr.jpg');
  once(px); once(fr); // the hook also runs for a --shot not in the timeline
  const cut = (a, b) => Buffer.compare(a.subarray(3 * 9 * 320), b.subarray(3 * 9 * 320));
  assert.equal(cut(px, fr), 0, 'manifest ax, ay px == fx, fy fractions (64 px sprite: 16/64 = .25, 48/64 = .75)');
  assert.equal(JSON.parse(fs.readFileSync(D + '/.fk_cache/clips.json')).clip_x.n, 60, 'clip from 1 s to 3 s at 30 fps = 60 frames');
  fs.rmSync(D, { recursive: true, force: true });
});
