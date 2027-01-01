// node --test: canvas fx state handling against a stateful ctx stub (no browser)
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
new Function(fs.readFileSync('filmkit/canvas/fx.js', 'utf8'))();

const ctx = () => {
  const stack = [], g = { globalAlpha: 1, globalCompositeOperation: 'source-over', filter: 'none', fillStyle: '#000', lineWidth: 1 };
  g.save = () => stack.push([g.globalAlpha, g.globalCompositeOperation, g.filter, g.fillStyle, g.lineWidth]);
  g.restore = () => { const s = stack.pop(); if (s) [g.globalAlpha, g.globalCompositeOperation, g.filter, g.fillStyle, g.lineWidth] = s; };
  return g;
};

test('fx.blurred: the unblurred (px < 0.4) path restores the caller ctx state', () => {
  const g = ctx(); Object.assign(g, { globalAlpha: 0.7, globalCompositeOperation: 'screen', filter: 'blur(1px)', fillStyle: '#123456', lineWidth: 5 });
  let drawn = 0;
  FK.blurred(g, 0.2, c => { drawn++; c.globalAlpha = 0.2; c.globalCompositeOperation = 'multiply'; c.filter = 'blur(9px)'; c.fillStyle = '#fff'; c.lineWidth = 9; });
  assert.strictEqual(drawn, 1);
  assert.deepStrictEqual([g.globalAlpha, g.globalCompositeOperation, g.filter, g.fillStyle, g.lineWidth], [0.7, 'screen', 'blur(1px)', '#123456', 5]);
});
test('fx.blurred: a throwing fn still restores the caller ctx state and the save stack', () => {
  const g = ctx(); Object.assign(g, { globalAlpha: 0.7, globalCompositeOperation: 'screen', filter: 'blur(1px)', fillStyle: '#123456', lineWidth: 5 });
  g.canvas = { width: 40, height: 30 }; g.getTransform = () => ({ a: 2, b: 0 }); g.drawImage = () => {}; g.setTransform = () => {}; g.clearRect = () => {};
  const stack = [], origSave = g.save, origRestore = g.restore;
  g.save = () => { stack.push(1); origSave.call(g); }; g.restore = () => { stack.pop(); origRestore.call(g); };
  const state = () => [g.globalAlpha, g.globalCompositeOperation, g.filter, g.fillStyle, g.lineWidth], want = state();
  const origMk = FK.mk; FK.mk = () => ({ getContext: () => g });
  try {
    assert.throws(() => FK.blurred(g, 0.2, c => { c.globalAlpha = 0.2; throw new Error('boom'); }));
    assert.deepStrictEqual(state(), want); assert.strictEqual(stack.length, 0);
    assert.throws(() => FK.blurred(g, 4, c => { c.globalAlpha = 0.3; c.filter = 'blur(3px)'; throw new Error('boom'); }));
    assert.deepStrictEqual(state(), want); assert.strictEqual(stack.length, 0);
  } finally { FK.mk = origMk; }
});
test('fx.water: rejects a non-positive or non-finite rowH instead of hanging', () => {
  const g = { globalAlpha: 1, save() {}, restore() {}, beginPath() {}, rect() {}, clip() {}, drawImage() {} };
  const P = { id: 'p', x: 0, y: 0, s: 1, el: {} };
  for (const rowH of [0, -3, NaN, Infinity, '3']) {
    assert.throws(() => FK.water(g, P, { x: 0, y: 0, w: 10, h: 10 }, 0, { rowH }), /rowH/);
  }
});
test('fx.castShadow: tints the silhouette with source-over so semi-transparent sprite alpha is not squared', () => {
  const g = ctx(); let mode;
  Object.assign(g, { translate() {}, transform() {}, rotate() {}, scale() {}, drawImage() {} });
  FK.need = () => ({ el: { naturalWidth: 64, naturalHeight: 64 }, m: {} });
  const origTinted = FK.tinted; FK.tinted = (k, im, c, a, m) => { mode = m; return im; };
  try {
    FK.castShadow(g, 's', 100, 200, { blur: 0 });
    assert.strictEqual(mode, 'source-over');
  } finally { FK.tinted = origTinted; delete FK.need; }
});
test('fx.castShadow: honours manifest ax/ay pixel anchors like FK.sprite', () => {
  const g = ctx(); const calls = [];
  Object.assign(g, { translate() {}, transform() {}, rotate() {}, scale() {}, drawImage(im, x, y) { calls.push([x, y]); } });
  FK.need = () => ({ el: { naturalWidth: 64, naturalHeight: 64 }, m: { ax: 16, ay: 48 } });
  const origTinted = FK.tinted; FK.tinted = (k, im) => im;
  try {
    FK.castShadow(g, 's', 100, 200, { blur: 0 });
    assert.deepStrictEqual(calls, [[-16, -48]]);
  } finally { FK.tinted = origTinted; delete FK.need; }
});
