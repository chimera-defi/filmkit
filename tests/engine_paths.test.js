// node --test: filmkit/canvas/engine.js refuses scripts and assets that leave the film origin
const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), vm = require('node:vm');

test('engine refuses network-path and traversing script and asset paths', async () => {
  const engine = fs.readFileSync(require.resolve('../filmkit/canvas/engine.js'), 'utf8');
  const ctx = { setTransform() {}, drawImage() {}, fillRect() {}, clearRect() {}, save() {}, restore() {}, beginPath() {}, rect() {}, clip() {} };
  const canvas = () => ({ getContext: () => ctx, toDataURL() {}, width: 0, height: 0 });
  const load = async (timeline, manifest = {}) => {
    const FK = Object.assign({}, require('../filmkit/canvas/core.js')), scripts = [];
    class Image {
      set src(v) { this._src = v; this.naturalWidth = 32; this.naturalHeight = 32; this.onload && this.onload(); }
      get src() { return this._src; }
    }
    const document = {
      getElementById: canvas,
      createElement: tag => tag === 'script' ? { tagName: 'SCRIPT' } : canvas(),
      head: { appendChild(el) { scripts.push(el.src); el.onload && el.onload(); } },
    };
    const fetch = async url => ({ ok: true, json: () => url === '/timeline.json' ? timeline
      : url === '/manifest.json' ? manifest : {} });
    vm.runInNewContext(engine, { window: { FK }, document, fetch, Image });
    await FK.init();
    await FK.load(0, 1);
    return scripts;
  };
  for (const bad of ['//evil.example/x.js', '\t/evil.example/x.js', '\n//evil.example/x.js'])
    await assert.rejects(load({ fps: 10, w: 32, h: 32, duration: 1, shots: [{ id: 'a', start: 0, end: 1, draw: bad }] }), /bad script path/);
  for (const bad of ['//evil.example/x.png', '/x.png', '../x.png', 'art\\x.png', '\t/evil.example/x.png']) {
    await assert.rejects(load({ fps: 10, w: 32, h: 32, duration: 1, shots: [{ id: 'a', start: 0, end: 1, src: bad }] }, { images: { ['src:' + bad]: { file: bad } } }), /bad asset path/);
  }
});
