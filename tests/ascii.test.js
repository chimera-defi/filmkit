const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs');
const FK = {W: 200, H: 100};
global.window = {FK};
let requests = 0;
global.XMLHttpRequest = class {
  open(method, url, async) { assert.equal(async, false); this.url = url; }
  send() { requests++; this.status = this.url.includes('missing') ? 404 : 200; this.responseText = '#.@rq\n .#\n'; }
};
new Function(fs.readFileSync('filmkit/helpers/ascii.js', 'utf8'))();
function frame(layer, t, opts = {}) {
  const calls = [], g = {globalAlpha: .5, save() { this.saved = this.globalAlpha; }, restore() { this.globalAlpha = this.saved; },
    beginPath() {}, arc(...a) { calls.push([...a, this.fillStyle, this.globalAlpha]); }, fill() {}};
  layer.draw(g, t, opts); assert.equal(g.globalAlpha, .5);
  return calls;
}
test('loads a map once, preserves gaps and dot tones, renders a transparent layer', () => {
  const before = requests, layer = FK.ascii('art/portrait.map.txt');
  const a = frame(layer, 0);
  assert.equal(requests - before, 1); assert.equal(a.length, 7);
  assert.ok(a[0][2] > a[1][2]); assert.ok(a[2][2] > a[0][2]);
  assert.ok(a[1][1] > a[0][1]);
  assert.deepEqual(frame(layer, 0), a); assert.equal(requests - before, 1);
});
test('intro reveal is clamped, complete at 1, empty at 0', () => {
  const layer = FK.ascii('map');
  assert.equal(frame(layer, 0, {u: 0}).length, 0);
  assert.equal(frame(layer, 0, {u: -2}).length, 0);
  const strength = a => a.reduce((s, dot) => s + dot.at(-1), 0);
  assert.ok(strength(frame(layer, 0, {u: .5})) < strength(frame(layer, 0, {u: 1})));
  assert.deepEqual(frame(layer, 0, {u: 1}), frame(layer, 0, {u: 2}));
});
test('loop closes and stays pure under out-of-order time, including negative time', () => {
  const layer = FK.ascii('map'), a = frame(layer, .5, {loop: 4});
  assert.notDeepEqual(frame(layer, 1.5, {loop: 4}), a);
  assert.deepEqual(frame(layer, 4.5, {loop: 4}), a);
  assert.deepEqual(frame(layer, -3.5, {loop: 4}), a);
  assert.deepEqual(frame(layer, .5, {loop: 4}), a);
  assert.throws(() => frame(layer, 0, {loop: 0}), /positive/);
});
test('missing or malformed maps fail loudly', () => {
  assert.throws(() => FK.ascii('missing'), /404/);
  assert.throws(() => FK.ascii('map', 'bad'), /map/);
  assert.throws(() => FK.ascii('map', '  \n'), /empty/);
});
test('non-string map url or text fails with an ascii error and no request', () => {
  const before = requests;
  for (const args of [[null], [42], ['map', null], ['map', 123], [undefined, '#']])
    assert.throws(() => FK.ascii(...args), /ascii: map (url|text) must be a string/);
  assert.equal(requests, before);
});
test('ring swells and brightens only the dots on its band, and is off by default', () => {
  const layer = FK.ascii('map', '###\n###\n###');
  const base = frame(layer, 0), none = frame(layer, 0, {ring: {cx: .5, cy: .5, r: 5, w: .05}});
  assert.deepEqual(none, base);
  const hit = frame(layer, 0, {ring: {cx: 1 / 6, cy: 1 / 6, r: 0, w: .2}});
  assert.ok(hit[0][2] > base[0][2]);           // dot at the ring centre grows
  assert.equal(hit.at(-1)[2], base.at(-1)[2]); // far corner untouched
  assert.ok(hit.every(c => c.at(-1) <= .5));   // alpha stays within the layer alpha
});
test('ring follows the rendered position of dim dots', () => {
  const layer = FK.ascii('map', '.');
  const base = frame(layer, 0);
  const hit = frame(layer, 0, {ring: {cx: .5, cy: 1.15 / 1.8, r: 0, w: .01}});
  assert.ok(hit[0][2] > base[0][2] * 1.7);
});
test('malformed options never reach the canvas as invalid radius or alpha', () => {
  const layer = FK.ascii('map', '###\n###\n###');
  const ok = calls => calls.length > 0 && calls.every(c =>
    [c[0], c[1], c[2], c.at(-1)].every(Number.isFinite) && c[2] >= 0 && c.at(-1) >= 0 && c.at(-1) <= .5);
  assert.ok(ok(frame(layer, 0, { ring: { cx: 1 / 6, cy: 1 / 6, r: 0, w: .2, gain: -2 } })));
  assert.ok(ok(frame(layer, 0, { u: NaN, alpha: NaN, ring: { r: NaN, w: NaN, gain: NaN } })));
  assert.ok(ok(frame(layer, 0, { x: NaN, y: Infinity, w: -5, h: NaN })));
  assert.ok(ok(frame(layer, NaN, null)));
});
