// node --test: FK.auto draws a walking subject (cycle frames, camera track) in pure node against stubs
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
const im = { naturalWidth: 300, naturalHeight: 200 }, calls = [], cams = [], shots = {};
global.XMLHttpRequest = class { open() {} send() { this.responseText = JSON.stringify({ images: { eL_fg: {}, eR_fg: {}, m1_mid: {} }, cycles: { gait_walk: { frames: [0, 1, 2, 3, 4, 5, 6, 7], n: 8, stride: 300, fx: .5, fy: 1 } } }); } };
const g = new Proxy({}, { get: (_, k) => (...a) => g, set: () => true });
Object.assign(FK, { W: 1920, H: 1080, shot: d => { shots[d.id] = d; }, A: { gait_walk: { frames: Array(8).fill(im), m: {} } }, LIGHT: { day: {} },
  camera: (g, c) => { cams.push(c); return { layer: (d, fn) => fn(g) }; }, plate: () => {}, haze: () => {}, motes: () => {}, shadow: () => {},
  grade: () => {}, vignette: () => {}, sprite: (g, id, x, y, o) => calls.push({ id, x, y, ...o }) });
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

test('auto.sway: deterministic, bounded <= 0.6 deg, distinct layer phase, continuous (non-zero at t=0 allowed)', () => {
  const maxRad = 0.6 * Math.PI / 180;
  for (const seed of [1, 7, 42, 999]) {
    for (const layer of [0, 1]) {
      for (let t = 0; t <= 10; t += 0.25) {
        const a = FK.auto.sway(t, seed, layer), b = FK.auto.sway(t, seed, layer);
        assert.strictEqual(a, b);
        assert.ok(Math.abs(a) <= maxRad + 1e-12, `sway ${a} exceeds 0.6 deg`);
      }
    }
    assert.notStrictEqual(FK.auto.sway(0, seed, 0), FK.auto.sway(0, seed, 1)); // different phase per layer
  }
  // non-zero at t=0 is intentional (continuous wind already in motion at shot start)
  assert.ok([1, 7, 42, 999].some(s => Math.abs(FK.auto.sway(0, s, 0)) > 1e-6));
});

test('FK.auto accepts a numeric shot id: a plan id may be a number', () => {
  FK.auto({ id: 7, seconds: 4, camera: { move: 'push' }, subject: { motion: 'breathe', x: .5, y: .9, h: .4 } });
  assert.ok(shots[7]);
  shots[7].draw(g, 1, .25, FK);
});

test('foreground overlap grows the layer inward without bringing its cut outer edge into frame', () => {
  FK.img = () => ({ el: { naturalWidth: 1600, naturalHeight: 900 } });
  FK.blurred = (lg, px, fn) => fn(lg);
  const baseK = 1080 * .95 / 900, baseW = 1600 * baseK;
  for (const [id, side] of [['eL', 'left'], ['eR', 'right']]) {
    FK.auto({ id, seconds: 4, camera: { move: 'push' }, fg: { side, overlap: .12 }, subject: null });
    calls.length = 0; shots[id].draw(g, 0, 0, FK);
    const s = calls.find(c => c.id === id + '_fg'), w = 1600 * s.s;
    if (side === 'left') {
      assert.ok(s.x <= 0, `left outer edge at ${s.x} is in frame`);
      assert.ok(s.x + w >= -1920 * .05 + baseW + .12 * 1920 - 1e-6);
    } else {
      assert.ok(s.x >= 1920, `right outer edge at ${s.x} is in frame`);
      assert.ok(s.x - w <= 1920 * 1.05 - baseW - .12 * 1920 + 1e-6);
    }
  }
});

test('mid edge layers keep their cut outer edge off-screen when the camera pans at full amount', () => {
  FK.img = () => ({ el: { naturalWidth: 1920, naturalHeight: 1080 } });
  FK.blurred = (lg, px, fn) => fn(lg);
  const oldCam = FK.camera; let c, d;
  FK.camera = (gg, cc) => { c = cc; return { layer: (dd, fn) => { d = dd; fn(gg); } }; };
  try {
    for (const [side, move] of [['right', 'pan-right'], ['left', 'pan-left']]) {
      FK.auto({ id: 'm1', seconds: 4, camera: { move, amount: 1 }, mid: { side }, subject: null });
      calls.length = 0; shots.m1.draw(g, 4, 1, FK);
      const s = calls.find(k => k.id === 'm1_mid'), outer = s.x + (960 - c.x) * d;
      if (side === 'right') assert.ok(outer >= 1920, `right mid edge at ${outer} is in frame`);
      else assert.ok(outer <= 0, `left mid edge at ${outer} is in frame`);
    }
  } finally { FK.camera = oldCam; }
});

test('bottom edge layers cover the full width through camera pans', () => {
  FK.img = () => ({ el: { naturalWidth: 1920, naturalHeight: 1080 } });
  FK.blurred = (lg, px, fn) => fn(lg);
  const oldCam = FK.camera; let c, d;
  FK.camera = (gg, cc) => { c = cc; return { layer: (dd, fn) => { d = dd; fn(gg); } }; };
  try {
    for (const move of ['pan-left', 'pan-right']) {
      FK.auto({ id: 'm1', seconds: 4, camera: { move, amount: 1 }, mid: { side: 'bottom' }, subject: null });
      calls.length = 0; shots.m1.draw(g, 4, 1, FK);
      const s = calls.find(k => k.id === 'm1_mid'), shift = (960 - c.x) * d, half = 1920 * s.s / 2;
      assert.ok(s.x + shift - half <= 0, `${move}: bottom left edge at ${s.x + shift - half} is in frame`);
      assert.ok(s.x + shift + half >= 1920, `${move}: bottom right edge at ${s.x + shift + half} is in frame`);
    }
  } finally { FK.camera = oldCam; }
});
