// node --test: FK.verbs pose curves (ride, hold, wave, look) are pure in t and bounded; auto.js scales the subject by shot scale
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
new Function(fs.readFileSync('filmkit/rig/rig.js', 'utf8'))(); new Function(fs.readFileSync('filmkit/helpers/verbs.js', 'utf8'))();
const o = { h: 400, dir: 1, u: .5, W: 1920 };

test('ride: two bobs per crank turn, wheel turns, bell flicks sometimes, travels with u', () => {
  const ys = [...Array(60)].map((_, i) => FK.verbs.pose('ride', i / 30, o).dy);
  assert.ok(Math.min(...ys) < -1e-3 && Math.max(...ys) <= 0 && Math.min(...ys) >= -0.012 * 400 - 1e-9);
  assert.notStrictEqual(FK.verbs.pose('ride', 1, o).wheel, FK.verbs.pose('ride', 2.1, o).wheel);
  assert.ok([...Array(120)].some((_, i) => FK.verbs.pose('ride', i / 30, o).bell !== 0));
  assert.ok(FK.verbs.pose('ride', 1, { ...o, u: 1 }).dx > FK.verbs.pose('ride', 1, { ...o, u: 0 }).dx);
  assert.deepStrictEqual(FK.verbs.pose('ride', 1.3, o), FK.verbs.pose('ride', 1.3, o));   // pure in t
});

test('hold lifts and settles, wave arm stays inside the rig.cut limit, look turns the head', () => {
  assert.strictEqual(FK.verbs.pose('hold', 0, o).dy, 0); assert.ok(FK.verbs.pose('hold', 2, o).dy < -5);
  const arm = [...Array(90)].map((_, i) => FK.verbs.pose('wave', i / 30, o).arm);
  assert.ok(Math.max(...arm) < 0.09 && Math.min(...arm) > -0.09 && Math.max(...arm) - Math.min(...arm) > 0.06);
  const head = [...Array(150)].map((_, i) => FK.verbs.pose('look', i / 30, o).head);
  assert.ok(Math.max(...head) - Math.min(...head) > 0.01);
  assert.deepStrictEqual(FK.verbs.names.sort(), ['hold', 'look', 'ride', 'wave']);
});

test('draw keeps the shadow on the ground while hold lifts and ride bobs the sprite', () => {
  const sp = [], sh = [], g = new Proxy({}, { get: () => () => g, set: () => true });
  Object.assign(FK, { img: () => ({ el: { naturalWidth: 300, naturalHeight: 500 } }),
    shadow: (...a) => sh.push(a), sprite: (g_, id, x, y, p) => sp.push({ x, y, ...p }) });
  const o = { k: .8, dir: 1, u: .5, W: 1920, shadow: { w: 216, h: 26, a: .4 } };
  FK.verbs.draw(g, 's1_subj', 900, 800, 2, { ...o, motion: 'hold' });
  assert.strictEqual(sp.length, 1); assert.ok(sp[0].y < 800);
  assert.strictEqual(sh.length, 1); assert.deepStrictEqual([sh[0][1], sh[0][2]], [900, 800]);
  assert.strictEqual(sp[0].shadow, undefined);
  sh.length = 0; sp.length = 0;
  FK.verbs.draw(g, 's1_subj', 900, 800, .13, { ...o, motion: 'ride' });
  assert.strictEqual(sh.length, 1); assert.strictEqual(sh[0][2], 800);
  assert.ok(sp[0].y < 800);
});

test('ride skips malformed wheels from the plan instead of crashing draw', () => {
  const strokes = [], g = new Proxy({}, { get: (_, k) => k === 'stroke' ? () => strokes.push(1) : () => g, set: () => true });
  Object.assign(FK, { shadow: () => {}, img: () => ({ el: { naturalWidth: 300, naturalHeight: 500 } }), sprite: () => {} });
  const base = { motion: 'ride', k: .8, dir: 1, u: .5, W: 1920 };
  for (const wheels of [[null], { length: 1 }, 'abc', [['x', 0, 1], [.2, .86, 0]]]) {
    strokes.length = 0;
    assert.doesNotThrow(() => FK.verbs.draw(g, 's1_subj', 900, 800, 0, { ...base, wheels }));
    assert.strictEqual(strokes.length, 0, `malformed wheels draw nothing for ${JSON.stringify(wheels)}`);
  }
  FK.verbs.draw(g, 's1_subj', 900, 800, 0, { ...base, wheels: [null, [.2, .86, .14]] });
  assert.ok(strokes.length >= 1);
});

test('draw: ride places the sprite and strokes spokes; wave and look cut one part; shot scale shrinks the subject', () => {
  const sp = [], cuts = [], strokes = [], g = new Proxy({}, { get: (_, k) => k === 'stroke' ? () => strokes.push(1) : () => g, set: () => true });
  Object.assign(FK, { shadow: () => {}, img: () => ({ el: { naturalWidth: 300, naturalHeight: 500 } }), sprite: (g, id, x, y, p) => sp.push({ x, y, ...p }) });
  FK.rig.cut = (g, id, x, y, b, parts) => cuts.push({ x, y, parts });
  const d = (motion, extra = {}) => FK.verbs.draw(g, 's1_subj', 900, 800, 1.2, { motion, k: .8, dir: 1, u: .5, W: 1920, ...extra });
  d('ride'); assert.strictEqual(sp.length, 1); assert.strictEqual(strokes.length, 0);   // no wheels declared: no overlay
  d('ride', { wheels: [[.2, .86, .14], [.8, .86, .14]] }); assert.strictEqual(sp.length, 2); assert.ok(strokes.length >= 1);
  d('wave'); d('look'); assert.strictEqual(cuts.length, 2); assert.strictEqual(cuts[0].parts.length, 1);
  assert.ok(Math.abs(cuts[0].parts[0].rot) < 0.09);
  new Function(fs.readFileSync('filmkit/helpers/auto.js', 'utf8'))();
  const shots = {}; FK.shot = s => { shots[s.id] = s; };
  Object.assign(FK, { W: 1920, H: 1080, A: {}, LIGHT: { day: {} }, camera: () => ({ layer: (dd, fn) => fn(g) }), plate: () => {}, haze: () => {}, motes: () => {},
    shadow: () => {}, grade: () => {}, vignette: () => {}, ease: { inOut3: x => x }, onTwos: FK.onTwos });
  global.XMLHttpRequest = class { open() {} send() { this.responseText = JSON.stringify({ images: { s2_subj: {} } }); } };
  sp.length = 0; FK.auto({ id: 's2', seconds: 4, scale: .5, camera: { move: 'push' }, fx: [], subject: { motion: 'ride', dir: 1, x: .5, y: .9, h: .6 } });
  shots.s2.draw(g, 1, .25, FK); assert.ok(Math.abs(sp.at(-1).sx - (.5 * .6 * 1080 / 500)) < 1e-9);
  let rx; FK.verbs.draw = (g2, id, x) => { rx = x; }; sp.length = 0;
  FK.auto({ id: 's2', seconds: 4, camera: { move: 'push' }, fx: [], subject: { motion: 'ride', dir: -1, x: .5, y: .9, h: .6 } });
  shots.s2.draw(g, 1, .9, FK); assert.strictEqual(rx, .5 * 1920);   // ride travels by its own dx only: auto.js adds no drift
});

test('ride wheels turn with travel direction: a leftward ride spins the wheels the other way', () => {
  const o = { h: 400, u: .5, W: 1920 };
  assert.strictEqual(FK.verbs.pose('ride', 1, { ...o, dir: -1 }).wheel, -FK.verbs.pose('ride', 1, { ...o, dir: 1 }).wheel);
});
