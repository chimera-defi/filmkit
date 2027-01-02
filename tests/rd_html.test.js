const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'filmkit/image/rd/rd.html'), 'utf8');
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];

function run(search) {
  const calls = [];
  const gl = new Proxy({}, { get: (_, k) => k === 'getShaderParameter' ? () => true : () => ({}) });
  const c2 = { getContext: () => ({ createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }), putImageData() {} }),
    toBlob: (cb) => cb({}) };
  const ctx = {
    location: { search }, URLSearchParams,
    document: { getElementById: () => ({ getContext: () => gl }), createElement: () => c2 },
    fetch: (url, opts) => { calls.push({ url, body: opts.body }); return Promise.resolve(); },
  };
  try { vm.runInNewContext(script, ctx); } catch (e) { calls.push({ url: 'sync-throw', body: String(e) }); }
  return new Promise(r => setTimeout(() => r(calls), 20));
}

test('rd.html rejects bad query input by posting /err instead of hanging or running', async () => {
  const ok = await run('f=0.039&k=0.0585&spf=1&nf=1&seeds=[[10,20,0]]');
  assert.deepStrictEqual(ok.map(c => c.url), ['/frame/0', '/done']);

  const tooMany = JSON.stringify(Array.from({ length: 33 }, () => [1, 2, 0]));
  for (const q of ['seeds=notjson', `seeds=${encodeURIComponent(tooMany)}`, 'nf=0', 'spf=2.5', 'f=abc']) {
    const calls = await run(q);
    assert.deepStrictEqual(calls.map(c => c.url), ['/err'], q);
  }
});
