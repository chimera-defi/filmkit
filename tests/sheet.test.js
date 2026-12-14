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
