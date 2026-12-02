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
