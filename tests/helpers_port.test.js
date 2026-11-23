// node --test: ported helpers load against a recording ctx stub and draw only inside their time windows (no browser)
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
const im = { naturalWidth: 40, naturalHeight: 60 }, calls = [];
FK.mk = () => ({ getContext: () => g });
FK.A = { r: { el: im, m: {} }, b: { frames: [im, im, im], m: { fps: 12, faces: 'right', wheels: [[10, 10, 5]] } } };
FK.need = id => FK.A[id];
FK.sprite = (g_, id, x, y, o) => calls.push(['sprite', id, o.frame, o.flip]);
const g = new Proxy({}, { get: (_, k) => (k === 'canvas' ? {} : k.startsWith('create') ? () => g : (...a) => { calls.push([k, ...a]); return g; }),
  set: () => true });
for (const h of ['particles', 'wheel', 'flight', 'splash']) new Function(fs.readFileSync(`filmkit/helpers/${h}.js`, 'utf8'))();
const n = f => { calls.length = 0; f(); return calls.length; };

test('core: anticipate, e, lerpLog', () => {
  assert.ok(FK.ease.anticipate(0.2) < 0); assert.ok(Math.abs(FK.ease.anticipate(1) - 1) < 1e-12);
  assert.strictEqual(FK.e('in', 2), 1); assert.strictEqual(FK.e(t => t * 3, 0.5), 1.5); assert.ok(Math.abs(FK.lerpLog(1, 4, 0.5) - 2) < 1e-12);
});
test('warp: strips drawn, dry only answers at(); at() is the pin point at the bottom', () => {
  assert.ok(n(() => FK.warp(g, 'r', 5, 9, 0.3, { n: 10 })) >= 30);
  let w; n(() => { w = FK.warp(g, 'r', 5, 9, 0.3, { fx: 0.5, fy: 1, dry: true }); }); assert.ok(!calls.some(c => c[0] === 'drawImage'));
  const [x, y] = w.at(20, 60); assert.ok(Math.abs(x - 5) < 1e-9 && Math.abs(y - 9) < 1e-9);
});
test('cycle: frame by time, flip by face; bird returns a pose; spokes strokes per wheel', () => {
  assert.strictEqual(FK.cycle(g, 'b', 2 / 12, 0, 0), 2);
  FK.cycle(g, 'b', 0, 0, 0, { face: 'left' }); assert.strictEqual(calls.at(-1)[3], true);
  const p = FK.bird(g, 'b', 1, [[0, 0, 0], [2, 200, 0]]); assert.ok(p.vx > 90 && p.flip === false);
  assert.ok(n(() => FK.spokes(g, 'b', 0.2, 0, 0)) > 12);
});
test('particles and splashes are silent outside their window, draw inside', () => {
  const S = FK.splashes;
  assert.strictEqual(n(() => { FK.dust(g, 0, 0, 5, 1); FK.scraps(g, 0, 0, 5, 1); S.ring(g, 0, 0, 5, 1); S.crown(g, 0, 0, 5, 1); }), 0);
  for (const f of [() => FK.dust(g, 0, 0, 0, 0.3), () => FK.scraps(g, 0, 0, 0, 0.3), () => S.ring(g, 0, 0, 0, 0.5),
    () => S.crown(g, 0, 0, 0, 0.2), () => S.wake(g, t => [t * 50, 0], 0.5), () => FK.glints(g, { pt: (x, y) => [x, y] }, { x: 0, y: 0, w: 9, h: 9 }, 1),
    () => FK.motes(g, 1, { soft: true })]) assert.ok(n(f) > 0);
  assert.ok(n(() => S.floater(g, 'b', 0, 0, 1, { alt: 2 })) > 0);
});
