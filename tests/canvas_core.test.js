// node --test tests/ : pure maths of filmkit/canvas/core.js (no browser)
const test = require('node:test'), assert = require('node:assert');
const FK = require('../filmkit/canvas/core.js');
const near = (a, b, e = 1e-9) => assert.ok(Math.abs(a - b) < e, `${a} !~ ${b}`);
const TL = {
  fps: 30, w: 1280, h: 720, duration: 3,
  shots: [{ id: 'a', start: 0, end: 2.2, draw: 'x.js', in: { type: 'fade', dur: 0.3 } },
    { id: 'b', start: 2.2, end: 3, src: 'b.png', in: { type: 'dissolve', dur: 0.4 } },
    { id: 'c', start: 3, end: 4, src: 'c.png', in: { type: 'cut' } }],
  end_fade: { start: 3.5, dur: 0.5 }, cues: { hit: 2.5 },
};

test('ease and keys hit their ends and hold', () => {
  for (const k of Object.keys(FK.ease)) { near(FK.ease[k](0), 0); near(FK.ease[k](1), 1); }
  const tr = [[1, 10], [2, [0, 4], 'in'], [3, [8, 0]]];
  assert.strictEqual(FK.keys(tr, 0), 10); assert.deepStrictEqual(FK.keys(tr, 9), [8, 0]);
  near(FK.keys([[0, 0], [2, 10]], 1), 5); near(FK.prog(5, 0, 10, 'in'), 0.25);
});
test('hash, rand and noise are deterministic', () => {
  assert.strictEqual(FK.hash(5, 2), FK.hash(5, 2)); assert.notStrictEqual(FK.hash(5, 2), FK.hash(6, 2));
  const a = FK.rand(3), b = FK.rand(3); assert.strictEqual(a(), b());
  for (let i = 0; i < 50; i++) assert.ok(Math.abs(FK.noise(i * 0.37, i * 0.11, 4)) <= 1);
  near(FK.spline([[0, 0, 0], [1, 10, 5], [2, 20, 0]], 1)[0], 10);
  const path = [[0, 0, 0], [1, 1920, 1080]];
  for (const t of [1, 2]) assert.deepStrictEqual(FK.spline(path, t), [1920, 1080]);
  assert.deepStrictEqual(FK.spline([[0, 10, 5]], 1), [10, 5]);
});
test('camera: depth 0 ignores the move, depth 1 centres the target, toScreen inverts', () => {
  const cam = { x: 900, y: 300, zoom: 1.5, rot: 0.1 }, W = 1280, H = 720;
  const m0 = FK.camMatrix(cam, 0, {}, W, H);
  [1, 0, 0, 1, 0, 0].forEach((v, i) => near(m0[i], v));
  const [sx, sy] = FK.apply(FK.camMatrix(cam, 1, {}, W, H), 900, 300);
  near(sx, W / 2); near(sy, H / 2);
  const m = FK.camMatrix(cam, 0.5, {}, W, H), det = m[0] * m[3] - m[1] * m[2], [px, py] = FK.apply(m, 123, 456);
  near(((px - m[4]) * m[3] - (py - m[5]) * m[2]) / det, 123); near((-(px - m[4]) * m[1] + (py - m[5]) * m[0]) / det, 456);
  near(FK.camMatrix({ x: 640, y: 360, zoom: 2 }, 0.5, {}, W, H)[0], 1.5);
  const a = FK.camMatrix({ shake: 8, t: 1.3 }, 1, {}, W, H), b = FK.camMatrix({ shake: 8, t: 1.3 }, 1, {}, W, H);
  assert.deepStrictEqual(a, b);
});
test('shotAt across cut and dissolve', () => {
  let r = FK.shotAt(TL, 1);
  assert.strictEqual(r.shot.id, 'a'); near(r.u, 1 / 2.2); assert.strictEqual(r.prev, null);
  r = FK.shotAt(TL, 2.4);
  assert.strictEqual(r.shot.id, 'b'); assert.strictEqual(r.prev.id, 'a'); near(r.mix, 0.5); near(r.t, 0.2);
  r = FK.shotAt(TL, 2.7);
  assert.strictEqual(r.prev, null); assert.strictEqual(FK.shotAt(TL, 3).shot.id, 'c');
  assert.strictEqual(FK.shotAt(TL, 3).prev, null);
});
test('cue lookup and fadeAlpha', () => {
  near(FK.cue(TL, 'hit'), 2.5); near(FK.cue(TL, 'hit', 'b'), 0.3);
  assert.throws(() => FK.cue(TL, 'nope')); assert.throws(() => FK.cue(TL, 'hit', 'zz'));
  near(FK.fadeAlpha(TL, 0), 1); near(FK.fadeAlpha(TL, 0.15), 0.5); near(FK.fadeAlpha(TL, 1), 0);
  near(FK.fadeAlpha(TL, 3.75), 0.5); near(FK.fadeAlpha(TL, 4), 1);
});
test('cue ignores inherited object properties', () => {
  const C = { ...TL, cues: {} };
  for (const name of ['toString', 'constructor', '__proto__', 'hasOwnProperty']) assert.throws(() => FK.cue(C, name), /no cue/);
});
test('fadeAlpha treats a fade without a positive dur as no fade', () => {
  const T = { fps: 30, duration: 2, shots: [{ id: 'a', start: 0, end: 2, draw: 'x', in: { type: 'fade' } }] };
  assert.strictEqual(FK.fadeAlpha(T, 0), 0);
  near(FK.fadeAlpha(T, 1), 0);
  const Z = { ...T, shots: [{ ...T.shots[0], in: { type: 'fade', dur: 0 } }] };
  assert.strictEqual(FK.fadeAlpha(Z, 0), 0);
  near(FK.fadeAlpha(Z, 1), 0);
});
test('fadeAlpha infers the last shot end when duration is omitted', () => {
  const inferred = { shots: [{ id: 'a', start: 0, end: 2 }], end_fade: { dur: 1 } };
  near(FK.fadeAlpha(inferred, 1.5), 0.5); near(FK.fadeAlpha(inferred, 2), 1);
});
test('rig blink: one blink per slot, none lost to jitter', () => {
  global.window = { FK: { ...FK } }; require('../filmkit/rig/rig.js'); const { blink } = window.FK.rig;
  let n = 0, prev = 0;
  for (let i = 0; i < 400 * 100; i++) { const v = blink(i / 100, { seed: 3 }); if (v > 0.9 && prev <= 0.9) n++; prev = v; }
  assert.ok(n >= 96 && n <= 101, 'blinks in 400 s at every=4: ' + n);
});

test('rig walk: frame advances with distance, wraps, bob peaks between contacts', () => {
  global.window = { FK: { ...FK } }; delete require.cache[require.resolve('../filmkit/rig/rig.js')];
  require('../filmkit/rig/rig.js'); const { walk } = window.FK.rig;
  const o = { n: 8, stride: 100, s: 2 };
  assert.equal(walk(0, o).frame, 0); assert.equal(walk(100, o).frame, 4); assert.equal(walk(200, o).frame, 0);
  assert.equal(walk(0, o).bob, 0); assert.ok(walk(50, o).bob > 2.9); assert.equal(walk(-1, o).frame, 7);
});
test('fadeAlpha infers the timeline duration for an end_fade without start', () => {
  const T = { ...TL, shots: TL.shots.map((s, i, a) => i === a.length - 1 ? { ...s, end: 4 } : s) };
  delete T.duration; T.end_fade = { dur: 0.5 };
  near(FK.fadeAlpha(T, 3.75), 0.5); near(FK.fadeAlpha(T, 4), 1); near(FK.fadeAlpha(T, 1), 0);
  T.end_fade = { dur: 0 }; assert.ok(Number.isFinite(FK.fadeAlpha(T, 4)));
});
test('an end_fade ending exactly at duration is black on the last frame', () => {
  const last = T => (Math.floor(T.duration * T.fps + 0.5) - 1) / T.fps;
  const short = { fps: 30, duration: 45, shots: [{ id: 'film', start: 0, end: 45, draw: 'x.js' }], end_fade: { start: 44.85, dur: 0.15 } };
  assert.strictEqual(FK.fadeAlpha(short, last(short)), 1);
  near(FK.fadeAlpha(short, 44.9), (44.9 - 44.85) / 0.15);
  const long = { fps: 30, duration: 45, shots: [{ id: 'film', start: 0, end: 45, draw: 'x.js' }], end_fade: { start: 44.6, dur: 0.4 } };
  assert.strictEqual(FK.fadeAlpha(long, last(long)), 1);
  near(FK.fadeAlpha(long, 44.8), (44.8 - 44.6) / 0.4);
});
