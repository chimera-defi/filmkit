// node --test: FK.auto draws a walking subject (cycle frames, camera track) in pure node against stubs
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
const im = { naturalWidth: 300, naturalHeight: 200 }, calls = [], cams = [], shots = {};
global.XMLHttpRequest = class { open() {} send() { this.responseText = JSON.stringify({ cycles: { gait_walk: { frames: [0, 1, 2, 3, 4, 5, 6, 7], n: 8, stride: 300, fx: .5, fy: 1 } } }); } };
const g = new Proxy({}, { get: (_, k) => (...a) => g, set: () => true });
Object.assign(FK, { W: 1920, H: 1080, shot: d => { shots[d.id] = d; }, A: { gait_walk: { frames: Array(8).fill(im), m: {} } }, LIGHT: { day: {} },
  camera: (g, c) => { cams.push(c); return { layer: (d, fn) => fn(g) }; }, plate: () => {}, haze: () => {}, motes: () => {}, shadow: () => {},
  grade: () => {}, vignette: () => {}, sprite: (g, id, x, y, o) => calls.push({ id, x, y, frame: o.frame, sx: o.sx }) });
new Function(fs.readFileSync('filmkit/rig/rig.js', 'utf8'))(); new Function(fs.readFileSync('filmkit/helpers/auto.js', 'utf8'))();

test('walk subject: cycle frame advances with distance, camera tracks the walker', () => {
  FK.auto({ id: 's1', seconds: 5, camera: { move: 'track', amount: 1 }, fx: ['mist'], subject: { motion: 'walk', dir: -1, pace: .9, x: .5, y: .9, h: .4 } });
  const draw = t => { calls.length = 0; shots.s1.draw(g, t, t / 5, FK); return { ...calls.at(-1), cam: cams.at(-1).x }; };
  const a = draw(0), b = draw(2), c = draw(2.2);
  assert.strictEqual(a.id, 'gait_walk'); assert.ok(a.sx < 0 && b.x < a.x);               // dir -1: mirrored, moving left
  assert.ok(Math.abs(b.cam - (960 + (b.x - 960))) < 1e-9); assert.notStrictEqual(b.frame, c.frame);
});

test('wide (non-track) gait shot: the walker stays inside .45 W however high pace, tracked shots keep pace', () => {
  const run = (id, move, pace) => { FK.auto({ id, seconds: 5, camera: { move, amount: .5 }, subject: { motion: 'walk', dir: 1, pace, x: .3, y: .9, h: .4 } });
    const at = t => { calls.length = 0; shots[id].draw(g, t, t / 5, FK); return calls.at(-1).x; }; return at(5) - at(0); };
  assert.ok(run('w1', 'drift', 3) <= .45 * 1920 + 1e-6); assert.ok(run('w2', 'drift', .9) <= .45 * 1920 + 1e-6);
  assert.ok(Math.abs(run('w3', 'drift', .1) - .1 * 5 * 300 * 2.16) < 1e-6);   // a slow pace is left alone
});
