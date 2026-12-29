const test = require('node:test'), assert = require('node:assert');
const fs = require('node:fs'), vm = require('node:vm');

test('sheet labels match the sampled video frames at 10 fps', async () => {
  const FK = {}, rendered = [], labels = [];
  const ctx = { setTransform() {}, drawImage() {}, fillText(text) { labels.push(text); } };
  const canvas = () => ({ getContext: () => ctx, toDataURL() {} });
  const document = { getElementById: canvas, createElement: canvas };
  const fetch = async url => ({ ok: true, json: () => url === '/timeline.json' ? { fps: 10, shots: [] } : {} });
  const engine = fs.readFileSync(require.resolve('../filmkit/canvas/engine.js'), 'utf8');
  vm.runInNewContext(engine, { window: { FK }, document, fetch });
  await FK.init();
  FK.renderT = t => rendered.push(t);
  FK.sheet([0.05, 0.15, 0.24, 0.3]);
  assert.deepStrictEqual(rendered, [0.1, 0.2, 0.2, 0.3]);
  assert.deepStrictEqual(labels, ['0.10s', '0.20s', '0.20s', '0.30s']);
});

test('a builtin shot with both src and clip plays the clip', async () => {
  const FK = Object.assign({}, require('../filmkit/canvas/core.js')), drawn = [];
  const ctx = { setTransform() {}, drawImage(...a) { drawn.push(a); }, fillRect() {}, clearRect() {}, save() {}, restore() {}, beginPath() {}, rect() {}, clip() {}, set globalAlpha(v) {} };
  const canvas = () => ({ getContext: () => ctx, toDataURL() {}, width: 0, height: 0 });
  class Image {
    set src(v) { this._src = v; this.naturalWidth = 32; this.naturalHeight = 32; setTimeout(() => this.onload && this.onload(), 0); }
    get src() { return this._src; }
  }
  const document = { getElementById: canvas, createElement: canvas, head: { appendChild() {} } };
  const fetch = async url => ({ ok: true, json: () => url === '/timeline.json'
    ? { fps: 10, w: 32, h: 32, duration: 1, shots: [{ id: 'a', start: 0, end: 1, src: 'plate.png', clip: 'take.mp4', in: { type: 'cut' } }] }
    : url === '/.fk_cache/clips.json' ? { 's:a': { n: 2, fps: 10 } } : {} });
  const engine = fs.readFileSync(require.resolve('../filmkit/canvas/engine.js'), 'utf8');
  vm.runInNewContext(engine, { window: { FK }, document, fetch, Image });
  await FK.init();
  await FK.load(0.2, 0.2);
  FK.renderT(0);
  assert.ok(drawn.some(a => a[0] && a[0].src === '/.fk_cache/clip_s_a/00001.jpg'), 'clip frame drawn, not the still src');
});

test('a builtin still move follows smoothstep like cut/camera.py', async () => {
  const FK = Object.assign({}, require('../filmkit/canvas/core.js')), drawn = [];
  const ctx = { setTransform() {}, drawImage(...a) { drawn.push(a); }, fillRect() {}, clearRect() {}, save() {}, restore() {}, beginPath() {}, rect() {}, clip() {} };
  const canvas = () => ({ getContext: () => ctx, toDataURL() {}, width: 0, height: 0 });
  class Image {
    set src(v) { this._src = v; this.naturalWidth = 32; this.naturalHeight = 32; setTimeout(() => this.onload && this.onload(), 0); }
    get src() { return this._src; }
  }
  const document = { getElementById: canvas, createElement: canvas, head: { appendChild() {} } };
  const fetch = async url => ({ ok: true, json: () => url === '/timeline.json'
    ? { fps: 10, w: 32, h: 32, duration: 1, shots: [{ id: 'a', start: 0, end: 1, src: 'plate.png', move: [1, 2, 0.5, 0.5, 0.5, 0.5], in: { type: 'cut' } }] }
    : {} });
  const engine = fs.readFileSync(require.resolve('../filmkit/canvas/engine.js'), 'utf8');
  vm.runInNewContext(engine, { window: { FK }, document, fetch, Image });
  await FK.init();
  await FK.load(0.25, 0.25);
  FK.renderT(0.25);
  // smoothstep(0.25) = 0.15625 -> cover 1.15625 -> 32 * 1.15625 = 37 px, centred on 16
  assert.strictEqual(drawn[0][3], 37);
  assert.strictEqual(drawn[0][1], -2.5);
});

test('FK.clip honours the documented a (alpha) option and restores it', async () => {
  const FK = Object.assign({}, require('../filmkit/canvas/core.js')), alphas = [];
  const stack = [];
  const ctx = { globalAlpha: 1, setTransform() {}, drawImage(...a) { alphas.push([a[0] && a[0].src, ctx.globalAlpha]); },
    fillRect() {}, clearRect() {}, save() { stack.push(ctx.globalAlpha); }, restore() { ctx.globalAlpha = stack.pop(); },
    beginPath() {}, rect() {}, clip() {} };
  const canvas = () => ({ getContext: () => ctx, toDataURL() {}, width: 0, height: 0 });
  class Image {
    set src(v) { this._src = v; this.naturalWidth = 32; this.naturalHeight = 32; setTimeout(() => this.onload && this.onload(), 0); }
    get src() { return this._src; }
  }
  const document = { getElementById: canvas, createElement: canvas, head: { appendChild() {} } };
  const fetch = async url => ({ ok: true, json: () => url === '/timeline.json'
    ? { fps: 10, w: 32, h: 32, duration: 1, shots: [{ id: 'a', start: 0, end: 1, in: { type: 'cut' } }] }
    : url === '/.fk_cache/clips.json' ? { c: { n: 2, fps: 10 } } : {} });
  const engine = fs.readFileSync(require.resolve('../filmkit/canvas/engine.js'), 'utf8');
  vm.runInNewContext(engine, { window: { FK }, document, fetch, Image });
  await FK.init();
  FK.shot({ id: 'a', assets: ['c'], draw(g) { FK.clip(g, 'c', 0, { a: 0.25 }); } });
  await FK.load(0.2, 0.2);
  FK.renderT(0);
  const hit = alphas.find(([src]) => src === '/.fk_cache/clip_c/00001.jpg');
  assert.ok(hit, 'clip frame drawn');
  assert.strictEqual(hit[1], 0.25);
  assert.strictEqual(ctx.globalAlpha, 1);
});
