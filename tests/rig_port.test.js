// node --test: rig cut/nod/flick/crank, face wet/tear and fold step load against a recording ctx stub (no browser)
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
const im = { naturalWidth: 100, naturalHeight: 80 }, calls = [];
const g = new Proxy({}, { get: (_, k) => (k === 'canvas' ? {} : k === 'getTransform' ? () => ({ id: calls.length }) : k.startsWith('create') ? () => g
  : (...a) => { calls.push([k, ...a]); return g; }), set: () => true });
FK.mk = () => ({ getContext: () => g }); FK.A = { s: { el: im, m: { fx: 0.5, fy: 1 } }, b: { frames: [im], m: {} } };
FK.tinted = (k, el) => el; FK.shadow = () => {}; FK.sprite = (g_, id, x, y, o) => calls.push(['sprite', y, o.sy]);
for (const h of ['face', 'fold']) new Function(fs.readFileSync(`filmkit/helpers/${h}.js`, 'utf8'))();
new Function(fs.readFileSync('filmkit/rig/rig.js', 'utf8'))();
const count = (k, f) => { calls.length = 0; f(); return calls.filter(c => c[0] === k).length; };

test('rig.cut: base + one cut per part, children use the parent matrix, cut cache is reused', () => {
  const parts = [{ poly: [[0, 0], [50, 0], [50, 40]], pivot: [10, 10], rot: 0.05 }, { poly: [[0, 0], [20, 0], [20, 20]], of: 0 }];
  const draw = () => FK.rig.cut(g, 's', 5, 6, { fx: 0.5, fy: 1, key: 'k' }, parts);
  assert.strictEqual(count('drawImage', draw), 6); // first call also builds: base + 2 cuts
  assert.strictEqual(count('drawImage', draw), 3); assert.strictEqual(count('setTransform', draw), 1);
  assert.throws(() => FK.rig.cut(g, 'nope', 0, 0, {}, []));
});
test('rig.cut: honours shadow and form options', () => {
  const shadows = [], forms = [];
  const origShadow = FK.shadow, origForm = FK.formOverlay;
  FK.shadow = (...a) => shadows.push(a);
  FK.formOverlay = (...a) => forms.push(a);
  try {
    const parts = [{ poly: [[0, 0], [40, 0], [40, 40]], pivot: [10, 10], rot: 0.04 }];
    FK.rig.cut(g, 's', 50, 60, { fx: 0.5, fy: 1, key: 'ks', shadow: { w: 80, h: 20, a: 0.4 }, form: { light: [-1, -0.7], c: '#5a5aa0', a: 0.42, k: 22 } }, parts);
    assert.strictEqual(shadows.length, 1);
    assert.deepStrictEqual(shadows[0].slice(1), [50, 60, 80, 20, { a: 0.4 }]);
    assert.strictEqual(forms.length, 0);   // posed parts: no form shade (it would sit on the rest pose)
    FK.rig.cut(g, 's', 50, 60, { fx: 0.5, fy: 1, key: 'ks', form: { light: [-1, -0.7], c: '#5a5aa0', a: 0.42, k: 22 } }, []);
    assert.strictEqual(forms.length, 1);   // unposed sprite: the form shade is drawn
    FK.rig.cut(g, 's', 50, 60, { fx: 0.5, fy: 1, key: 'ks' }, parts);
    assert.strictEqual(shadows.length, 1); assert.strictEqual(forms.length, 1); // no shadow/form when omitted
  } finally { FK.shadow = origShadow; FK.formOverlay = origForm; }
});
test('rig.cut: default anchor falls back to manifest fx/fy fractions like FK.sprite', () => {
  const anchor = id => { calls.length = 0; FK.rig.cut(g, id, 5, 6, { key: 'anch-' + id }, []); return calls.find(c => c[0] === 'translate' && c[1] !== 5 && c[2] !== 6); };
  assert.deepStrictEqual(anchor('s'), ['translate', -50, -80]); // manifest fx .5, fy 1
  assert.deepStrictEqual(anchor('b'), ['translate', -50, -80]); // default .5, 1
});
test('rig.strips: honours manifest ax/ay anchors like FK.sprite', () => {
  FK.A.st = { frames: [im], m: { ax: 10, ay: 20 } };
  calls.length = 0;
  FK.rig.strips(g, 'st', 100, 50, { s: 1, frame: 0, x1: 0.5, dy: () => 0, n: 2 });
  const right = calls.filter(c => c[0] === 'drawImage').at(-1);
  assert.strictEqual(right[6], 140); assert.strictEqual(right[7], 30);
});
test('rig.strips: non-finite or huge strip counts are bounded instead of looping forever', () => {
  FK.A.st = { frames: [im], m: {} };
  for (const n of [Infinity, NaN, -3, 1e9]) {
    calls.length = 0;
    FK.rig.strips(g, 'st', 100, 50, { s: 1, frame: 0, x1: 0.5, dy: () => 0, n });
    assert.ok(calls.filter(c => c[0] === 'drawImage').length <= 257, String(n));
  }
});
test('rig.cut: missing, forward, self and cyclic parents fall back to the root pose', () => {
  const strict = new Proxy(g, { get: (t, k) => (k === 'setTransform' ? m => { if (!m || typeof m !== 'object') throw new TypeError('setTransform !matrix'); } : t[k]) });
  const p = [[0, 0], [20, 0], [20, 20]];
  const cases = {
    missing: [{ poly: p, of: 5 }], forward: [{ poly: p, of: 1 }, { poly: p }],
    self: [{ poly: p, of: 0 }], cyclic: [{ poly: p, of: 1 }, { poly: p, of: 0 }],
    strKey: [{ poly: p }, { poly: p, of: 'constructor' }], proto: [{ poly: p }, { poly: p, of: '__proto__' }],
  };
  for (const [name, parts] of Object.entries(cases)) assert.doesNotThrow(() => FK.rig.cut(strict, 's', 0, 0, { key: 'bad-' + name }, parts), name);
});
test('rig.walk: a zero-length stride stays finite and holds the contact pose', () => {
  assert.deepStrictEqual(FK.rig.walk(10, { n: 8, stride: 0 }), { frame: 0, bob: 0, ph: 0 });
});
test('rig nod / flick / crank: stepped on twos, bounded, deterministic', () => {
  const { nod, flick, crank } = FK.rig;
  assert.strictEqual(nod(1.01, { seed: 2 }), nod(1.04, { seed: 2 })); assert.strictEqual(Math.abs(nod(3, { amp: 0, seed: 2 })), 0);
  assert.ok(Math.abs(nod(7.3, { amp: 2 })) < 4 * Math.PI / 180);
  let hit = 0; for (let t = 0; t < 40; t += 1 / 12) { const v = flick(t, 1); assert.ok(Math.abs(v) <= 1); if (v) hit++; }
  assert.ok(hit > 10); assert.strictEqual(crank(0, 0.5), 0); assert.strictEqual(crank(1, 0.5), 0.5); assert.strictEqual(crank(1.99, 1), crank(1.95, 1));
});
test('face.wet is silent at k 0 and draws a tear film and highlights at k 1; tear draws a rim and a dot', () => {
  const w = () => FK.face.wet(g, [10, 10], 5, 8, 1, 0.3, [0, 20, 20, 22]);
  assert.strictEqual(count('fill', () => FK.face.wet(g, [10, 10], 5, 8, 0, 0, [0, 20, 20, 22])), 0);
  assert.strictEqual(count('fill', w), 3); assert.strictEqual(count('stroke', w), 1);
  assert.strictEqual(count('fill', () => FK.face.tear(g, [[0, 0], [5, 20]], 0.5)), 2); assert.strictEqual(count('stroke', () => FK.face.tear(g, [[0, 0], [5, 20]], 0.5)), 3);
});
test('fold step: the pop squash holds on 4 steps (o.step) or interpolates', () => {
  const sy = (u, step) => { calls.length = 0; FK.fold(g, 0, 0, u, { src: im, cycle: 'b', step }); return calls.find(c => c[0] === 'sprite')[2]; };
  assert.strictEqual(sy(0.6, true), sy(0.61, true)); assert.notStrictEqual(sy(0.6, false), sy(0.61, false));
  assert.ok(Math.abs(sy(0.6, true) - 0.8 * 1.2) < 1e-9);
});

test('rig.follow: share, dead zone without a jump, cap, lag', () => {
  const P = { head: { k: 0.4, dead: 2 }, specs: { k: 1, max: 3 }, hat: { k: 0.5, lag: 0.25 } };
  const at = v => FK.rig.follow(v, 0, P);
  assert.strictEqual(at(1.5).head, 0); assert.ok(Math.abs(at(2.01).head) < 0.01); assert.ok(Math.abs(at(-7).head + 2) < 1e-9);
  assert.strictEqual(at(10).specs, 3); assert.strictEqual(at(-10).specs, -3);
  const r = FK.rig.follow(t => t * 4, 1, P); assert.ok(Math.abs(r.hat - 1.5) < 1e-9); assert.ok(Math.abs(r.specs - 3) < 1e-9);
});
test('rig.cut: a part cut erases every earlier descendant, not only direct children', () => {
  const parts = [
    { poly: [[0, 0], [60, 0], [60, 60]], pivot: [5, 5] },
    { poly: [[0, 0], [30, 0], [30, 30]], of: 0 },
    { poly: [[0, 0], [15, 0], [15, 15]], of: 1 },
  ];
  const fills = () => { calls.length = 0; FK.rig.cut(g, 's', 5, 6, { fx: 0.5, fy: 1, key: 'desc-' + fills.n++ }, parts); return calls.filter(c => c[0] === 'fill').length; };
  fills.n = 0;
  assert.strictEqual(fills(), 6); // base 3, cut0 erases child + grandchild, cut1 erases the grandchild
});
test('rig.cut: the ancestor walk stops at a forward parent, as drawing does', () => {
  const tri = [[0, 0], [15, 0], [15, 15]];
  const parts = [{ poly: tri, of: 1 }, { poly: tri }, { poly: tri, of: 0 }]; // part 0 draws at the root, so 1 is no ancestor of 2
  calls.length = 0; FK.rig.cut(g, 's', 5, 6, { fx: 0.5, fy: 1, key: 'fwd-chain' }, parts);
  assert.strictEqual(calls.filter(c => c[0] === 'fill').length, 4); // base 3, cut0 erases part 2
});
