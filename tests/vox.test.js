// node --test: the vox-map pack draws frame 0 and later frames against a recording ctx stub (no browser)
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js'), D = 'filmkit/styles/vox_map/';
const files = { '/filmkit/styles/vox_map/tokens.json': D + 'tokens.json', '/story_resolved.json': 'tests/fixtures/vox_story_resolved.json' };
global.XMLHttpRequest = function () {
  this.open = (m, u) => { this.u = u; }; this.send = () => { const f = files[this.u]; this.status = f ? 200 : 404; this.responseText = f ? fs.readFileSync(f, 'utf8') : ''; };
};
let calls = 0;
const g = new Proxy({}, { get: (_, k) => (k === 'measureText' ? () => ({ width: 40 }) : k === 'getImageData' ? (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) })
  : k.startsWith('create') ? () => g : () => { calls++; return g; }), set: () => true });
Object.assign(FK, { W: 1920, H: 1080, wait: [], A: {}, mk: (w, h) => ({ width: w, height: h, getContext: () => g }), shot(d) { FK.shots = { ...FK.shots, [d.id]: d }; } });
global.window = { FK };
for (const n of ['map', 'ink', 'collage', 'vox']) new Function(fs.readFileSync(D + n + '.js', 'utf8'))();

test('FK.vox registers the shot; frame 0, a zoom-in frame and the last frame draw without throwing', () => {
  const v = FK.vox(), S = JSON.parse(fs.readFileSync(files['/story_resolved.json'], 'utf8'));
  assert.ok(FK.shots.vox);
  for (const f of [0, 30, 100, 150, 175, 215, 238]) { calls = 0; FK.shots.vox.draw(g, f / S.fps); assert.ok(calls > 50, 'frame ' + f); }
});
test('camera: smoothstep between keys, zoom in log space, holds at the end', () => {
  const v = FK.vox();
  assert.ok(Math.abs(v.camAt(0).z - 0.6) < 1e-9); assert.ok(Math.abs(v.camAt(300).z - 0.4) < 1e-9);
  const mid = v.camAt(56 + 11).z; assert.ok(Math.abs(mid - Math.sqrt(0.6 * 0.32)) < 1e-9);
});
test('fixture: frames numeric, every element has a start', () => {
  const S = JSON.parse(fs.readFileSync(files['/story_resolved.json'], 'utf8'));
  for (const e of S.elements) assert.strictEqual(typeof e.at, 'number', e.type);
  for (const k of S.camera) assert.strictEqual(typeof k.at, 'number');
});
