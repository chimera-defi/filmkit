// node --test: character helpers (face, puppet, rigid): edge cases and canvas-state balance (no browser)
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const { spawnSync } = require('node:child_process');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
let canvases = [];
const newCtx = canvas => ({
  canvas, calls: [], fills: 0, fillRects: [], translates: [], ellipses: [], quads: [],
  save() { this.calls.push(['save']); }, restore() { this.calls.push(['restore']); },
  beginPath() { this.calls.push(['beginPath']); },
  moveTo(x, y) { this.calls.push(['moveTo', x, y]); },
  lineTo(x, y) { this.calls.push(['lineTo', x, y]); },
  closePath() { this.calls.push(['closePath']); },
  fill() { this.calls.push(['fill']); this.fills++; },
  stroke() { this.calls.push(['stroke']); }, clip() { this.calls.push(['clip']); },
  translate(x, y) { this.calls.push(['translate', x, y]); this.translates.push([x, y]); },
  rotate(a) { this.calls.push(['rotate', a]); }, scale(x, y) { this.calls.push(['scale', x, y]); },
  drawImage(...a) { this.calls.push(['drawImage', ...a]); },
  setTransform(...a) { this.calls.push(['setTransform', ...a]); },
  clearRect(...a) { this.calls.push(['clearRect', ...a]); },
  getTransform() { return { transformPoint: ({ x, y }) => [x, y] }; },
  ellipse(x, y, rx, ry, rot, a, b) { this.calls.push(['ellipse', x, y, rx, ry, rot, a, b]); this.ellipses.push([x, y, rx, ry]); },
  arc(...a) { this.calls.push(['arc', ...a]); },
  quadraticCurveTo(...a) { this.calls.push(['quadraticCurveTo', ...a]); this.quads.push(a); },
  fillRect(x, y, w, h) { this.calls.push(['fillRect', x, y, w, h]); this.fillRects.push([x, y, w, h]); },
  createRadialGradient() { return { addColorStop() {} }; },
  createLinearGradient() { return { addColorStop() {} }; },
});
const mk = (w, h) => {
  const canvas = { width: w, height: h };
  canvas._ctx = newCtx(canvas); canvas.getContext = () => canvas._ctx;
  canvases.push(canvas); return canvas;
};
FK.mk = mk;
FK.place = (g, x, y, o = {}) => { g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale((o.flip ? -1 : 1) * (o.sx ?? o.s ?? 1), o.sy ?? o.s ?? 1); };
FK.tinted = (k, el) => el;
FK.A = {}; FK.need = id => FK.A[id]; FK.sprite = () => {};
for (const h of ['face', 'puppet', 'rigid']) new Function(fs.readFileSync(`filmkit/helpers/${h}.js`, 'utf8'))();
const balances = g => g.calls.filter(c => c[0] === 'save').length === g.calls.filter(c => c[0] === 'restore').length;

test('puppet.lid: skin defaults like FK.rig.lid when omitted', () => {
  const g = newCtx({ width: 100, height: 100 });
  assert.doesNotThrow(() => FK.puppet.lid(g, { x: 50, y: 50, rx: 10, ry: 10, k: 0.5 }));
  assert.strictEqual(g.fillStyle, '#e8b894');
  assert.ok(balances(g));
});
test('puppet.lid: at a half blink the lid fill ends at the lash line', () => {
  const g = newCtx({ width: 100, height: 100 });
  FK.puppet.lid(g, { x: 50, y: 50, rx: 10, ry: 50, k: 0.5, skin: '#fff' });
  const rect = g.fillRects.at(-1), lashY = g.quads.at(-1)[3];
  assert.ok(rect[1] + rect[3] <= lashY + 1e-6, `fill bottom ${rect[1] + rect[3]} runs past lash ${lashY}`);
  assert.ok(balances(g));
});
test('puppet.part: anchor defaults to bottom centre and honours manifest ax/ay', () => {
  const im = { naturalWidth: 40, naturalHeight: 60 };
  FK.A.pa0 = { el: im, m: {} }; FK.A.pa1 = { el: im, m: { ax: 7, ay: 9 } };
  const g0 = newCtx({ width: 100, height: 100 });
  FK.puppet.part(g0, 'pa0', 50, 60, { key: 'pa0' }, []);
  assert.deepStrictEqual(g0.translates[1], [-20, -60]);
  const g1 = newCtx({ width: 100, height: 100 });
  FK.puppet.part(g1, 'pa1', 50, 60, { key: 'pa1' }, []);
  assert.deepStrictEqual(g1.translates[1], [-7, -9]);
  assert.ok(balances(g0) && balances(g1));
});
test('puppet.part: tint applies to an override src canvas', () => {
  const src = { width: 10, height: 10 }, sentinel = { width: 10, height: 10 };
  let calls = 0;
  const orig = FK.tinted;
  FK.tinted = (k, el, c, a, mode) => {
    calls++; assert.strictEqual(el, src); assert.strictEqual(c, '#f00'); assert.strictEqual(a, 1); assert.strictEqual(mode, 'source-atop');
    return sentinel;
  };
  canvases = [];
  try {
    const g = newCtx({ width: 100, height: 100 });
    FK.puppet.part(g, 'ptint', 50, 50, { src, key: 'tint-src-test', tint: { c: '#f00', a: 1, mode: 'source-atop' } }, []);
    assert.strictEqual(calls, 1);
    assert.ok(canvases[0]._ctx.calls.some(c => c[0] === 'drawImage' && c[1] === sentinel));
    assert.ok(balances(g));
  } finally { FK.tinted = orig; }
});
test('puppet.part: an ancestor cut erases grandchildren too', () => {
  FK.A.pc0 = { el: { naturalWidth: 40, naturalHeight: 40 }, m: {} };
  const parts = [
    { poly: [[5, 5], [35, 5], [35, 35], [5, 35]] },
    { poly: [[8, 8], [20, 8], [20, 20], [8, 20]], of: 0 },
    { poly: [[10, 10], [15, 10], [15, 15], [10, 15]], of: 1 },
  ];
  canvases = [];
  const g = newCtx({ width: 100, height: 100 });
  FK.puppet.part(g, 'pc0', 50, 50, { key: 'pc0' }, parts);
  assert.strictEqual(canvases.length, 4);
  assert.strictEqual(canvases[1]._ctx.fills, 2);
  assert.ok(balances(g));
});
test('puppet.part: invalid parents fall back to the root pose and follow the draw order', () => {
  FK.A.pp0 = { el: { naturalWidth: 40, naturalHeight: 40 }, m: {} };
  const tri = [[5, 5], [35, 5], [35, 35], [5, 35]];
  const cases = {
    missing: [{ poly: tri, of: 5 }], forward: [{ poly: tri, of: 1 }, { poly: tri }],
    self: [{ poly: tri, of: 0 }], cyclic: [{ poly: tri, of: 1 }, { poly: tri, of: 0 }],
  };
  for (const [name, parts] of Object.entries(cases)) {
    const g = newCtx({ width: 100, height: 100 });
    g.setTransform = (...a) => { assert.ok(a[0], `${name}: setTransform got no matrix`); g.calls.push(['setTransform', ...a]); };
    canvases = [];
    assert.doesNotThrow(() => FK.puppet.part(g, 'pp0', 50, 50, { key: 'bad-' + name }, parts), name);
    assert.ok(balances(g), name);
  }
  canvases = [];
  const g = newCtx({ width: 100, height: 100 });
  const parts = [{ poly: tri, of: 1 }, { poly: tri }, { poly: tri, of: 0 }]; // part 0 draws at root, so 1 is no ancestor of 2
  FK.puppet.part(g, 'pp0', 50, 50, { key: 'fwd-chain' }, parts);
  assert.strictEqual(canvases[1]._ctx.fills, 1); // cut0 erases part 2
  assert.strictEqual(canvases[2]._ctx.fills, 0); // cut1 erases nothing
});
test('puppet.part: inherited or non-index part parents fall back to the root pose', () => {
  FK.A.pq0 = { el: { naturalWidth: 40, naturalHeight: 40 }, m: {} };
  const tri = [[5, 5], [35, 5], [35, 35], [5, 35]];
  const parts = [{ poly: tri }, { poly: tri, of: '__proto__' }, { poly: tri, of: 'length' }, { poly: tri, of: 0 }];
  canvases = [];
  const g = newCtx({ width: 100, height: 100 });
  const mats = [];
  g.setTransform = (...a) => { mats.push(a[0]); g.calls.push(['setTransform', ...a]); };
  FK.puppet.part(g, 'pq0', 50, 50, { key: 'pq0' }, parts);
  assert.strictEqual(mats.length, 1);
  assert.strictEqual(typeof mats[0].transformPoint, 'function');
  assert.ok(balances(g));
});
test('puppet.blink: keeps blinking after the first 200 cached times', () => {
  let hit = 0;
  for (let t = 1000; t < 1010; t += 1 / 60) if (FK.puppet.blink(t, { seed: 3, every: 4 }) > 0) hit++;
  assert.ok(hit > 0, 'blink is silent after the cached times run out');
});
test('face.wet: sag 0 is honoured, not replaced by the default 5', () => {
  const g = newCtx({ width: 100, height: 100 });
  FK.face.wet(g, [50, 50], 10, 10, 1, 0, [0, 20, 20, 22], { sag: 0 });
  assert.strictEqual(g.quads[0][1], 22);
  assert.ok(balances(g));
});
test('face.tear: the bead sits at fraction p along the path', () => {
  const g = newCtx({ width: 100, height: 100 });
  FK.face.tear(g, [[0, 0], [10, 0], [20, 0], [30, 0], [40, 0]], 0.25, 4);
  assert.strictEqual(g.ellipses.at(-1)[0], 10);
  assert.ok(balances(g));
});
test('face.stroke: frac .25 draws a quarter of the 28-step path', () => {
  const g = newCtx({ width: 100, height: 100 });
  FK.face.stroke(g, [[0, 0], [10, 0], [20, 0], [30, 0], [40, 0]], 4, [0, 0, 0], 1, 0.25);
  assert.strictEqual(g.calls.filter(c => c[0] === 'moveTo' || c[0] === 'lineTo').length, 16);
  assert.ok(balances(g));
});
test('face.stroke: frac 0 draws no ink', () => {
  const g = newCtx({ width: 100, height: 100 });
  FK.face.stroke(g, [[0, 0], [10, 0], [20, 0]], 4, [0, 0, 0], 1, 0);
  assert.strictEqual(g.calls.length, 0);
  assert.ok(balances(g));
});
test('face.stroke: frac above 1 clamps to the full path', () => {
  const g = newCtx({ width: 100, height: 100 });
  assert.doesNotThrow(() => FK.face.stroke(g, [[0, 0], [10, 0], [20, 0]], 4, [0, 0, 0], 1, 1.5));
  assert.strictEqual(g.calls.filter(c => c[0] === 'moveTo' || c[0] === 'lineTo').length, 58);
  assert.ok(balances(g));
});
test('face.stroke and tear: a one-point path does not crash', () => {
  const g = newCtx({ width: 100, height: 100 });
  assert.doesNotThrow(() => FK.face.stroke(g, [[5, 5]], 4, [0, 0, 0]));
  assert.doesNotThrow(() => FK.face.tear(g, [[5, 5]], 0.5, 4));
  assert.ok(balances(g));
});
test('face.skin and ink: invalid or out-of-bounds boxes are safe', () => {
  const seen = [], ctx = { drawImage() {}, getImageData(x, y, w, h) {
    assert.ok(w > 0 && h > 0 && x >= 0 && y >= 0 && x + w <= 20 && y + h <= 20);
    seen.push([x, y, w, h]); return { data: new Uint8ClampedArray(w * h * 4) };
  } };
  const orig = FK.mk; FK.mk = () => ({ getContext: () => ctx });
  try {
    const el = { naturalWidth: 20, naturalHeight: 20 };
    assert.deepStrictEqual(FK.face.skin(el, 5, 5, -1), [0, 0, 0]);
    assert.deepStrictEqual(FK.face.ink(el, 5, 5, 0, 0), [20, 14, 12]);
    assert.deepStrictEqual(FK.face.ink(el, -5, 14, 100, 100), [20, 14, 12]);
    assert.deepStrictEqual(seen.at(-1), [0, 14, 20, 6]);
  } finally { FK.mk = orig; }
});
test('rigid.draw: a degenerate camera draws nothing rather than non-finite rects', () => {
  FK.A.train0 = { el: { naturalWidth: 100, naturalHeight: 80 }, m: {} };
  canvases = [];
  const R = FK.rigid({ f: 1000, cx: 640, cy: 300, vpx: 900, rails: [100, 100, 620] },
    { id: 'train0', F0: 20, FC: 40, gap: [60, 80], rows: () => ({ belt: 20, bb: 50, rail: 70 }) });
  const g = newCtx({ width: 640, height: 360 });
  assert.doesNotThrow(() => R.draw(g, 20, {}));
  const all = [g, ...canvases.map(c => c._ctx)];
  assert.strictEqual(all.some(ctx => ctx.calls.some(c => c.slice(1).some(v => typeof v === 'number' && !Number.isFinite(v)))), false);
  assert.ok(balances(g));
});

test('rigid rejects steps that cannot advance the sprite columns', () => {
  const cam = { f: 1000, cx: 640, cy: 300, vpx: 900, rails: [549, 351, 620] };
  for (const step of [0, -1, Number.MIN_VALUE, Infinity, '5']) {
    assert.throws(() => FK.rigid(cam, { F0: 20, FC: 40, gap: [60, 80], step }), RangeError);
  }
});

test('rigid rejects steps too small for the column span', () => {
  FK.A.train0 = { el: { naturalWidth: 100, naturalHeight: 80 }, m: {} };
  const cam = { f: 1000, cx: 640, cy: 300, vpx: 900, rails: [549, 351, 620] };
  assert.throws(() => FK.rigid(cam, { F0: 20, FC: 40, gap: [60, 80], step: 1e-14 }), RangeError);
  const R = FK.rigid(cam, { id: 'train0', F0: 20, FC: 40, gap: [60, 80], step: 0.03, rows: () => ({ belt: 20, bb: 50, rail: 70 }) });
  const g = newCtx({ width: 640, height: 360 });
  assert.throws(() => R.draw(g, 20, { cars: 100 }), RangeError);
});

test('rigid.draw: malformed zoom-blur vanishing points are ignored, not thrown or non-finite', () => {
  FK.A.train0 = { el: { naturalWidth: 100, naturalHeight: 80 }, m: {} };
  canvases = [];
  const R = FK.rigid({ f: 1000, cx: 640, cy: 300, vpx: 900, rails: [549, 351, 620] },
    { id: 'train0', F0: 20, FC: 40, gap: [60, 80], rows: () => ({ belt: 20, bb: 50, rail: 70 }) });
  for (const vp of [undefined, null, [NaN, 300], [900, Infinity], ['900', 300]]) {
    const g = newCtx({ width: 640, height: 360 });
    assert.doesNotThrow(() => R.draw(g, 20, { zoomBlur: { eps: 0.1, n: 4, vp } }));
    const all = [g, ...canvases.map(c => c._ctx)];
    assert.strictEqual(all.some(ctx => ctx.calls.some(c => c.slice(1).some(v => typeof v === 'number' && !Number.isFinite(v)))), false);
    assert.ok(balances(g));
  }
});

test('rigid.draw: bounds cars and zoom-blur samples so option counts cannot hang', () => {
  const code = `const fs=require('fs'), FK=require('./filmkit/canvas/core.js');global.window={FK};
const c=new Proxy({canvas:{width:640,height:360}}, {get:(t,k)=>k in t?t[k]:k==='getTransform'?()=>({transformPoint:({x,y})=>[x,y]}):()=>c,set:()=>true});
FK.mk=()=>({width:640,height:360,getContext:()=>c});FK.need=id=>({el:{naturalWidth:100,naturalHeight:80}});
new Function(fs.readFileSync('./filmkit/helpers/rigid.js','utf8'))();
const R=FK.rigid({f:1000,cx:640,cy:300,vpx:900,rails:[549,351,620]},{id:'train0',F0:20,FC:40,gap:[60,80],carLen:12,rows:()=>({belt:20,bb:50,rail:70})});
for (const cars of [Infinity, NaN, -3, 1e9]) R.draw(c,20,{cars});
for (const n of [Infinity, NaN, -2, 1e9]) R.draw(c,20,{zoomBlur:{vp:[900,300],eps:0.1,n}});`;
  const r = spawnSync(process.execPath, ['-e', code], { timeout: 4000, encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.error ? String(r.error.message) : r.stderr);
});
