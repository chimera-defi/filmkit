// node --test: nature helpers (water, particles, fold, flight, wheel, rail) edge cases and purity
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const { spawnSync } = require('child_process');
const root = path.join(__dirname, '..'), corePath = path.join(root, 'filmkit/canvas/core.js');
const FK = require(corePath);
global.window = { FK };
const im = { naturalWidth: 40, naturalHeight: 60 }, zero = { naturalWidth: 0, naturalHeight: 0, width: 0, height: 0 };
let calls = [], mkcalls = [];
const recCtx = log => {
  const st = { depth: 0 };
  const g = new Proxy({}, {
    get(_, k) {
      if (k === 'canvas') return {};
      if (k === 'save') return () => { st.depth++; log.push(['save']); };
      if (k === 'restore') return () => { st.depth--; if (st.depth < 0) throw new Error('unbalanced restore'); log.push(['restore']); };
      if (k.startsWith('create')) return () => g;
      return (...a) => { log.push([k, ...a]); return g; };
    },
    set: (_, k, v) => { log.push(['set', k, v]); return true; }
  });
  return { g, st };
};
const main = recCtx(calls), g = main.g;
FK.mk = () => ({ width: 0, height: 0, naturalWidth: 40, naturalHeight: 60, getContext: () => recCtx(mkcalls).g });
FK.A = {
  r: { el: im, m: {} }, z: { el: zero, m: {} },
  b: { frames: [im, im, im], m: { fps: 12, faces: 'right', wheels: [[10, 10, 5]] } }
};
FK.need = id => FK.A[id];
FK.shadow = () => {};
FK.sprite = (g_, id, x, y, o) => calls.push(['sprite', id, y, o.frame, o.flip, o.sx, o.sy]);
for (const h of ['particles', 'wheel', 'flight', 'water', 'fold']) {
  new Function(fs.readFileSync(path.join(root, `filmkit/helpers/${h}.js`), 'utf8'))();
}
const rail = require(path.join(root, 'filmkit/helpers/rail.js'));
const run = f => { calls.length = 0; mkcalls.length = 0; const r = f(); return { r, calls: calls.slice() }; };
const finite = v => typeof v !== 'number' || Number.isFinite(v);
const allFinite = log => log.every(c => c.every(finite));

test('rail: single-point and empty rails are zero-length and usable', () => {
  const R = rail([[5, 6]]);
  assert.strictEqual(R.len, 0);
  assert.deepStrictEqual(R.at(0), [5, 6, 0]);
  assert.deepStrictEqual(R.at(99), [5, 6, 0]);
  assert.strictEqual(R.dAt(5), 0); assert.strictEqual(R.yAt(5), 6);
  assert.deepStrictEqual(R.place(0, 3), { x: 5, y: 6, a: 0 });
  const E = rail([]);
  assert.strictEqual(E.len, 0);
  assert.deepStrictEqual(E.at(0), [0, 0, 0]);
  assert.strictEqual(E.yAt(0), 0);
});

test('rail: dAt/yAt work on decreasing x-monotone rails', () => {
  const D = rail([[100, 0], [50, 50], [0, 100]]), half = Math.hypot(50, 50) / 2;
  assert.ok(Math.abs(D.dAt(75) - half) < 1e-9);
  assert.ok(Math.abs(D.yAt(75) - 25) < 1e-9);
  const [x, y] = D.at(D.dAt(75));
  assert.ok(Math.abs(x - 75) < 1e-6 && Math.abs(y - 25) < 1e-6);
});

test('rail: place with zero half keeps the local tangent', () => {
  const R = rail([[0, 0], [30, 40], [90, 40]]), p = R.place(25, 0), t = R.at(25);
  assert.deepStrictEqual([p.x, p.y], [t[0], t[1]]);
  assert.ok(Math.abs(p.a - t[2]) < 1e-12);
});

test('rail: repeated start point keeps the outgoing tangent', () => {
  const R = rail([[0, 0], [0, 0], [0, 10]]);
  const a = R.at(0), p = R.place(0, 0);
  assert.ok(Math.abs(a[2] - Math.PI / 2) < 1e-12);
  assert.ok(Math.abs(p.a - Math.PI / 2) < 1e-12);
  assert.deepStrictEqual([a[0], a[1], p.x, p.y], [0, 0, 0, 0]);
});

test('rail: malformed and non-finite geometry stays finite', () => {
  const R = rail([[0, 0], [NaN, 10], [Infinity, 20]]);
  assert.ok(Number.isFinite(R.len));
  assert.ok(R.at(NaN).every(Number.isFinite));
  assert.ok(R.dAt(NaN) === 0 && Number.isFinite(R.yAt(NaN)));
  assert.ok(Object.values(R.place(NaN, Infinity)).every(Number.isFinite));
  const E = rail(null);
  assert.strictEqual(E.len, 0);
  assert.deepStrictEqual(E.at(1), [0, 0, 0]);
});

test('rail: at/dAt/yAt sanitize non-number and non-finite query arguments', () => {
  const R = rail([[0, 0], [10, 0]]);
  assert.deepStrictEqual(R.at('5'), [0, 0, 0]);
  assert.strictEqual(R.dAt('5'), 0);
  assert.strictEqual(R.yAt(5n), 0);
  assert.ok(Number.isFinite(R.dAt(5n)) && Number.isFinite(R.yAt(Infinity)));
});

test('rail: huge coordinates do not overflow and sparse points do not throw', () => {
  const H = rail([[1e308, 0], [-1e308, 0]]);
  assert.ok(Number.isFinite(H.len));
  assert.ok(H.at(0).every(Number.isFinite) && H.at(H.len).every(Number.isFinite));
  assert.ok(Number.isFinite(H.dAt(0)) && Number.isFinite(H.yAt(0)));
  assert.ok(Object.values(H.place(0, 1)).every(Number.isFinite));
  const S = []; S[0] = [0, 0]; S[2] = [10, 10];
  const R = rail(S);
  assert.ok(Number.isFinite(R.len));
  assert.ok(R.at(0).every(Number.isFinite) && R.at(R.len).every(Number.isFinite));
});

test('spokes and warp honor manifest pixel anchors (ax, ay) like FK.sprite', () => {
  FK.A.px = { el: im, m: { ax: 10, ay: 20 } };
  FK.A.pc = { frames: [im, im, im], m: { ax: 10, ay: 20, wheels: [[10, 10, 5]] } };
  const w = run(() => FK.warp(g, 'px', 5, 9, 0, { dry: true, amp: 0 })).r;
  assert.deepStrictEqual(w.at(10, 20), [5, 9]);
  const s = run(() => FK.spokes(g, 'pc', 0.2, 5, 9));
  assert.ok(s.calls.some(c => c[0] === 'translate' && c[1] === -10 && c[2] === -20));
  delete FK.A.px; delete FK.A.pc;
});

test('cycle: distance mode without a positive stride falls back to time, never NaN', () => {
  assert.strictEqual(run(() => FK.cycle(g, 'b', 2 / 12, 0, 0, { dist: 0 })).r, 2);
  assert.strictEqual(run(() => FK.cycle(g, 'b', 5 / 12, 0, 0, { dist: 10, stride: 0 })).r, 2);
  assert.strictEqual(run(() => FK.cycle(g, 'b', 0, 0, 0, { dist: 200, stride: 300 })).r, 2);
});

test('cycle: distance mode accounts for sprite scale', () => {
  assert.strictEqual(run(() => FK.cycle(g, 'b', 0, 0, 0, { dist: 400, stride: 300, s: 2 })).r, 2);
  assert.strictEqual(run(() => FK.cycle(g, 'b', 0, 0, 0, { dist: 400, stride: 300, sx: -2 })).r, 2);
});

test('warp: zero scale and zero-size sources stay finite; at() collapses to the anchor', () => {
  const y = run(() => FK.warp(g, 'r', 5, 9, 0.3, { n: 4, s: 0, amp: 10 }));
  assert.ok(y.calls.some(c => c[0] === 'drawImage') && allFinite(y.calls));
  assert.deepStrictEqual(y.r.at(0, 0), [5, 9]);
  const x = run(() => FK.warp(g, 'r', 5, 9, 0.3, { n: 4, s: 0, axis: 'x', amp: 10 }));
  assert.ok(x.calls.some(c => c[0] === 'drawImage') && allFinite(x.calls));
  assert.deepStrictEqual(x.r.at(0, 0), [5, 9]);
  const z = run(() => FK.warp(g, 'z', 5, 9, 0.3, { n: 2, amp: 10 }));
  assert.ok(allFinite(z.calls));
  assert.deepStrictEqual(z.r.at(0, 0), [5, 9]);
});

test('wheel bounds warp strips and spoke counts and tolerates bad frames so hostile options cannot hang', () => {
  const wheel = path.join(root, 'filmkit/helpers/wheel.js');
  const code = `const fs=require('fs'), FK=require(${JSON.stringify(corePath)});global.window={FK};
const im={naturalWidth:40,naturalHeight:60}, huge={naturalWidth:1e9,naturalHeight:1e9};
FK.A={r:{el:im,m:{}}, h:{el:huge,m:{}}, b:{frames:[im,im],m:{wheels:[[10,10,5]]}}};FK.need=id=>FK.A[id];
const g=new Proxy({}, {get:(_,k)=>(k==='canvas'?{}:k.startsWith('create')?()=>g:(...a)=>g),set:()=>true});
new Function(fs.readFileSync(${JSON.stringify(wheel)},'utf8'))();
for (const n of [Infinity, -Infinity, NaN, -3, 1e9]) {
  FK.warp(g, 'r', 5, 9, 0.3, { n }); FK.spokes(g, 'b', 0.2, 0, 0, { n, frame: n });
}
FK.warp(g, 'h', 5, 9, 0.3, {});
FK.spokes(g, 'b', 0.2, 0, 0, { frame: 1e9 });`;
  const r = spawnSync(process.execPath, ['-e', code], { timeout: 4000, encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.error ? String(r.error.message) : r.stderr);
});

test('fold: non-finite progress and negative scale stay finite for the canvas', () => {
  const orig = FK.shadow; let args;
  FK.shadow = (...a) => { args = a; if (!(a[3] >= 0) || !(a[4] >= 0)) throw new Error('negative shadow radius'); };
  try {
    const inf = run(() => FK.fold(g, 0, 0, Infinity, { src: im, cycle: 'b' }));
    assert.ok(allFinite(inf.calls) && args.every(finite) && inf.calls.some(c => c[0] === 'sprite'));
    const neg = run(() => FK.fold(g, 0, 0, 0.8, { src: im, cycle: 'b', k: -1 }));
    assert.ok(args[3] >= 0 && args[4] >= 0 && allFinite(neg.calls));
  } finally { FK.shadow = orig; }
});

const spriteSy = (u, step) => {
  const { calls: cs } = run(() => FK.fold(g, 0, 0, u, { src: im, cycle: 'b', step }));
  return cs.find(c => c[0] === 'sprite')[6];
};

test('fold: step poses end on the settle pose (no pop at u = 0.7)', () => {
  const held = spriteSy(0.699999, true), settle = spriteSy(0.7, true), smooth = spriteSy(0.7, false);
  assert.ok(Math.abs(held - settle) < 1e-3, `${held} vs ${settle}`);
  assert.ok(Math.abs(settle - smooth) < 1e-12);
  assert.ok(Math.abs(spriteSy(0.6, true) - 0.8 * 1.2) < 1e-12);
});

test('fold: negative flap time wraps the frame instead of indexing before frame 0', () => {
  const frame = t => { calls.length = 0; FK.fold(g, 0, 0, 1, { src: im, cycle: 'b', t }); return calls.find(c => c[0] === 'sprite')[3]; };
  assert.strictEqual(frame(-0.1), 1);
});

test('fold: non-finite placement, shadow and flap options stay finite and hold frame 0', () => {
  const orig = FK.shadow; let args;
  FK.shadow = (...a) => { args = a; };
  try {
    const { calls: cs } = run(() => FK.fold(g, 0, 0, 1, { src: im, cycle: 'b', bs: NaN, by: NaN, feet: Infinity, sha: NaN, t: Infinity }));
    assert.ok(allFinite(cs) && args.every(finite) && Number.isFinite(args[5].a));
    assert.strictEqual(cs.find(c => c[0] === 'sprite')[3], 0);
    for (const t of [NaN, Infinity, -Infinity, 1e308]) {
      calls.length = 0; FK.fold(g, 0, 0, 1, { src: im, cycle: 'b', t });
      assert.strictEqual(calls.find(c => c[0] === 'sprite')[3], 0);
    }
  } finally { FK.shadow = orig; }
});

test('bakeCycle: canvas frames keep their width and height', () => {
  const oldMk = FK.mk, dims = [];
  FK.mk = (w, h) => { dims.push([w, h]); return { width: w, height: h, getContext: () => recCtx([]).g }; };
  const frame = { width: 40, height: 60 };
  FK.A.bake_src = { frames: [frame, frame], m: { fps: 12 } };
  try {
    const id = FK.bakeCycle('bake_src', 'bake_dst', () => {});
    assert.strictEqual(id, 'bake_dst');
    assert.deepStrictEqual(dims, [[40, 60], [40, 60]]);
    assert.deepStrictEqual(FK.A.bake_dst.frames.map(f => [f.naturalWidth, f.naturalHeight]), [[40, 60], [40, 60]]);
  } finally { FK.mk = oldMk; delete FK.A.bake_src; delete FK.A.bake_dst; }
});

test('bakeCycle: prototype keys are baked as own assets, not inherited Object keys', () => {
  const oldMk = FK.mk, frame = { width: 4, height: 6 };
  FK.mk = () => ({ width: 4, height: 6, getContext: () => recCtx([]).g });
  FK.A.bake_src2 = { frames: [frame], m: { fps: 12 } };
  try {
    for (const id of ['constructor', '__proto__']) {
      let n = 0;
      assert.strictEqual(FK.bakeCycle('bake_src2', id, () => { n++; }), id);
      assert.strictEqual(Object.prototype.hasOwnProperty.call(FK.A, id), true);
      assert.strictEqual(n, 1);
      assert.strictEqual(FK.A[id].frames.length, 1);
      assert.strictEqual(FK.bakeCycle('bake_src2', id, () => { n++; }), id);
      assert.strictEqual(n, 1);
      delete FK.A[id];
    }
    assert.strictEqual(Object.getPrototypeOf(FK.A), Object.prototype);
    assert.strictEqual(FK.A.constructor, Object);
  } finally { FK.mk = oldMk; delete FK.A.bake_src2; }
});

test('dust and scraps are silent at the end of their life and when life is zero', () => {
  assert.strictEqual(run(() => FK.dust(g, 0, 0, 0, 0.9)).calls.filter(c => c[0] === 'drawImage').length, 0);
  assert.strictEqual(run(() => FK.dust(g, 0, 0, 0, 0, { life: 0 })).calls.length, 0);
  assert.strictEqual(run(() => FK.scraps(g, 0, 0, 0, 2.6)).calls.filter(c => c[0] === 'fill' || c[0] === 'stroke').length, 0);
  assert.strictEqual(run(() => FK.scraps(g, 0, 0, 0, 0, { life: 0 })).calls.length, 0);
  assert.ok(run(() => FK.dust(g, 0, 0, 0, 0.1)).calls.some(c => c[0] === 'drawImage'));
  assert.ok(run(() => FK.scraps(g, 0, 0, 0, 0.1)).calls.some(c => c[0] === 'fill'));
});

test('petals, soft motes and glints keep finite geometry on zero-size rects', () => {
  const p = run(() => FK.petals(g, 1, { rect: [10, 20, 0, 0], n: 3, seed: 1 }));
  assert.strictEqual(p.calls.filter(c => c[0] === 'ellipse').length, 3);
  assert.ok(allFinite(p.calls));
  const m = run(() => FK.motes(g, 1, { soft: true, rect: [10, 20, 0, 0], n: 3, seed: 1 }));
  assert.strictEqual(m.calls.filter(c => c[0] === 'drawImage').length, 3);
  assert.ok(allFinite(m.calls));
  const gl = run(() => FK.surf.glints(g, { pt: (x, y) => [x, y] }, { x: 0, y: 0, w: 9, h: 0 }, 1, { n: 3, seed: 1 }));
  assert.ok(gl.calls.some(c => c[0] === 'moveTo'));
  assert.ok(allFinite(gl.calls));
});

test('petals, motes and splash sanitize malformed options and never pass negative radii', () => {
  for (const f of [
    () => FK.petals(g, NaN, { n: 3, rect: [10, 'x', Infinity, 0], fall: NaN, wind: Infinity, size: [-5, -2], a: NaN }),
    () => FK.motes(g, NaN, { n: 3, rect: [10, 20, NaN, 0], vx: NaN, vy: Infinity, size: [-2, -1], a: NaN }),
    () => FK.motes(g, NaN, { soft: true, n: 3, rect: [10, 20, NaN, 0], size: [-3, -1], a: NaN }),
    () => FK.splash(g, NaN, NaN, NaN, NaN, { r: -10, squash: -1 }),
    () => FK.splash(g, 0, 0, 0, 0.5, { r: -10, squash: -1 }),
    () => FK.petals(g, 0, null), () => FK.motes(g, 0, null), () => FK.splash(g, 0, 0, 0, 0.5, null)
  ]) {
    const { calls: cs } = run(f);
    assert.ok(allFinite(cs), JSON.stringify(cs.filter(c => !c.every(finite))));
    for (const c of cs) {
      if (c[0] === 'ellipse') assert.ok(c[3] >= 0 && c[4] >= 0, `negative ellipse radius: ${c}`);
      if (c[0] === 'arc') assert.ok(c[3] >= 0, `negative arc radius: ${c}`);
      if (c[0] === 'drawImage') assert.ok(c[3] >= 0 && c[4] >= 0, `negative image size: ${c}`);
    }
  }
});

test('petals and motes clamp the alpha option to the canvas range', () => {
  for (const a of [-1, 2]) for (const f of [
    () => FK.petals(g, 0, { n: 1, a }), () => FK.motes(g, 0, { n: 1, a }), () => FK.motes(g, 0, { n: 1, soft: true, a })
  ]) {
    const alphas = run(f).calls.filter(c => c[0] === 'set' && c[1] === 'globalAlpha').map(c => c[2]);
    assert.ok(alphas.length > 0 && alphas.every(v => v >= 0 && v <= 1), `${a}: ${alphas}`);
  }
});

test('soft motes fade any CSS colour, not only rgba', () => {
  const stops = [], oldMk = FK.mk;
  const ctx = { set fillStyle(v) { this._f = v; }, get fillStyle() { return this._f; },
    createRadialGradient: () => ({ addColorStop: (o, col) => stops.push(col) }), fillRect() {} };
  FK.mk = () => ({ getContext: () => ctx });
  try { run(() => FK.motes(g, 0, { soft: true, n: 1, c: '#abcdef' })); } finally { FK.mk = oldMk; }
  assert.deepStrictEqual(stops, ['rgba(171,205,239,1)', 'rgba(171,205,239,0.45)', 'rgba(171,205,239,0)']);
});

test('dust fades any CSS colour, not only rgba', () => {
  const stops = [], oldMk = FK.mk;
  const ctx = { set fillStyle(v) { this._f = v; }, get fillStyle() { return this._f; },
    createRadialGradient: () => ({ addColorStop: (o, col) => stops.push(col) }), fillRect() {} };
  FK.mk = () => ({ getContext: () => ctx });
  try { run(() => FK.dust(g, 0, 0, 0, 0.1, { n: 1, c: '#abcdef' })); } finally { FK.mk = oldMk; }
  assert.deepStrictEqual(stops, ['rgba(171,205,239,1)', 'rgba(171,205,239,0.45)', 'rgba(171,205,239,0)']);
});

test('dust colour cache is safe for prototype keys', () => {
  const drawn = [], oldMk = FK.mk;
  const ctx = { fillStyle: '', createRadialGradient: () => ({ addColorStop() {} }), fillRect() {} };
  const canvas = { getContext: () => ctx };
  FK.mk = () => canvas;
  const g2 = { save() {}, restore() {}, drawImage(img) { drawn.push(img); } };
  try { for (const c of ['__proto__', 'constructor']) run(() => FK.dust(g2, 0, 0, 0, 0.1, { n: 1, c })); }
  finally { FK.mk = oldMk; }
  assert.deepStrictEqual(drawn, [canvas, canvas]);
});

test('motes colour cache is safe for prototype keys', () => {
  const drawn = [], oldMk = FK.mk;
  const ctx = { fillStyle: '', createRadialGradient: () => ({ addColorStop() {} }), fillRect() {} };
  const canvas = { getContext: () => ctx };
  FK.mk = () => canvas;
  const g2 = { save() {}, restore() {}, drawImage(img) { drawn.push(img); } };
  try { for (const c of ['__proto__', 'constructor']) run(() => FK.motes(g2, 0, { soft: true, n: 1, c })); }
  finally { FK.mk = oldMk; }
  assert.deepStrictEqual(drawn, [canvas, canvas]);
});

test('soft motes tolerate non-string colour options', () => {
  for (const c of [null, 5, {}, []]) {
    const r = run(() => FK.motes(g, 0, { soft: true, n: 1, c }));
    assert.strictEqual(r.calls.filter(x => x[0] === 'drawImage').length, 1);
    assert.ok(allFinite(r.calls));
  }
});

test('water ring, wake and splash draw nothing when their duration is zero', () => {
  assert.strictEqual(run(() => FK.surf.ring(g, 0, 0, 0, 0, { life: 0 })).calls.length, 0);
  assert.strictEqual(run(() => FK.surf.wake(g, t => [t, 0], 0.3, { life: 0 })).calls.length, 0);
  assert.strictEqual(run(() => FK.splash(g, 0, 0, 0, 0, { life: 0 })).calls.length, 0);
});

test('wake and floater return for zero sampling intervals', () => {
  const water = path.join(root, 'filmkit/helpers/water.js');
  const code = `const fs=require('fs'), FK=require(${JSON.stringify(corePath)});global.window={FK};
const g=new Proxy({}, {get:(_,k)=>(k==='canvas'?{}:k.startsWith('create')?()=>g:(...a)=>g),set:()=>true});
new Function(fs.readFileSync(${JSON.stringify(water)},'utf8'))();
FK.surf.wake(g, t=>[t,0], 1, {step:0});
FK.surf.floater(g, 'bird', 0, 0, 1, {ringT:0, until:0});`;
  const r = spawnSync(process.execPath, ['-e', code], { timeout: 2000, encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.error ? String(r.error.message) : r.stderr);
});

test('water bounds option counts and sampling intervals so hostile values cannot hang', () => {
  const water = path.join(root, 'filmkit/helpers/water.js');
  const code = `const fs=require('fs'), FK=require(${JSON.stringify(corePath)});global.window={FK};
const im={naturalWidth:40,naturalHeight:60};FK.A={b:{frames:[im,im],m:{}}};FK.need=id=>FK.A[id];FK.sprite=()=>{};
const g=new Proxy({}, {get:(_,k)=>(k==='canvas'?{}:k.startsWith('create')?()=>g:(...a)=>g),set:()=>true});
new Function(fs.readFileSync(${JSON.stringify(water)},'utf8'))();
const P={pt:(x,y)=>[x,y]};
for (const n of [Infinity, -Infinity, NaN, -3, 1e9]) {
  FK.surf.ring(g, 0, 0, 0, 0.5, {n}); FK.surf.crown(g, 0, 0, 0, 0.2, {n});
  FK.surf.glints(g, P, {x:0,y:0,w:9,h:9}, 1, {n});
}
FK.surf.wake(g, t=>[t,0], 1, {step:1e-9});
FK.surf.wake(g, t=>[t,0], 1e16);
FK.surf.floater(g, 'b', 0, 0, 1, {ringT:1e-9, until:2});`;
  const r = spawnSync(process.execPath, ['-e', code], { timeout: 4000, encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.error ? String(r.error.message) : r.stderr);
});

test('water floater clamps frame and alt options to valid cycle frames', () => {
  const water = path.join(root, 'filmkit/helpers/water.js');
  const code = `const fs=require('fs'), FK=require(${JSON.stringify(corePath)});global.window={FK};
const im={naturalWidth:40,naturalHeight:60};FK.A={b:{frames:[im,im],m:{}}};FK.need=id=>FK.A[id];
const seen=[];
FK.sprite=(g,id,x,y,o)=>{const f=o.frame||0, base=FK.need(id).frames[f]; if(!base) throw new Error('bad frame '+f); seen.push(f);};
const g=new Proxy({}, {get:(_,k)=>(k==='canvas'?{}:k.startsWith('create')?()=>g:(...a)=>g),set:()=>true});
new Function(fs.readFileSync(${JSON.stringify(water)},'utf8'))();
for (const frame of [-1, 1.5, 9, NaN, Infinity]) {
  for (const alt of [-2, NaN, Infinity, 9]) FK.surf.floater(g, 'b', 0, 0, 0, { frame, alt });
}
if (seen.some(f => !Number.isInteger(f) || f < 0 || f > 1)) throw new Error('out of range '+seen);`;
  const r = spawnSync(process.execPath, ['-e', code], { timeout: 4000, encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.error ? String(r.error.message) : r.stderr);
});

test('dust and scraps bound particle counts and reject non-finite values', () => {
  const flight = path.join(root, 'filmkit/helpers/flight.js');
  const code = `const fs=require('fs'), FK=require(${JSON.stringify(corePath)});global.window={FK};
const g=new Proxy({}, {get:(_,k)=>(k==='canvas'?{}:k.startsWith('create')?()=>g:(...a)=>g),set:()=>true});
FK.mk=()=>({getContext:()=>g});
new Function(fs.readFileSync(${JSON.stringify(flight)},'utf8'))();
for (const n of [Infinity, -Infinity, NaN, -3, 0]) {
  FK.dust(g, 0, 0, 0, 0.1, { n }); FK.scraps(g, 0, 0, 0, 0.1, { n });
}
FK.dust(g, 0, 0, 0, 0.1, { n: 1e9 }); FK.scraps(g, 0, 0, 0, 0.1, { n: 1e9 });`;
  const r = spawnSync(process.execPath, ['-e', code], { timeout: 4000, encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.error ? String(r.error.message) : r.stderr);
});

test('helpers restore canvas state and are independent of frame order', () => {
  const frames = [0.3, 1.1, 2.4], ops = [
    t => FK.petals(g, t, { seed: 3 }), t => FK.motes(g, t, { seed: 3 }),
    t => FK.motes(g, t, { soft: true, seed: 3 }), t => FK.splash(g, 10, 20, 0.2, t),
    t => FK.cycle(g, 'b', t, 0, 0, { dist: t * 50 }), t => FK.spokes(g, 'b', t, 0, 0),
    t => FK.warp(g, 'r', 5, 9, t, { n: 4 }), t => FK.bird(g, 'b', t, () => [0, 0]),
    t => FK.dust(g, 0, 0, 0, t), t => FK.scraps(g, 0, 0, 0, t),
    t => FK.fold(g, 0, 0, Math.min(1, t / 3), { src: im, cycle: 'b' })
  ];
  for (const t of frames) for (const f of ops) {
    const before = main.st.depth;
    run(() => f(t));
    assert.strictEqual(main.st.depth, before);
  }
  const snap = order => order.map(t => ops.map(f => { calls.length = 0; f(t); return calls.slice(); }));
  assert.deepStrictEqual(snap([...frames].reverse()).reverse(), snap(frames));
});

test('petals, motes and splash bound option counts so hostile values cannot hang', () => {
  const helpers = path.join(root, 'filmkit/helpers/particles.js');
  const code = `const fs=require('fs'), FK=require(${JSON.stringify(corePath)});global.window={FK};
const g=new Proxy({}, {get:(_,k)=>(k==='canvas'?{}:k.startsWith('create')?()=>g:(...a)=>g),set:()=>true});
FK.mk=()=>({getContext:()=>g});
new Function(fs.readFileSync(${JSON.stringify(helpers)},'utf8'))();
for (const n of [Infinity, -Infinity, NaN, -3, 0, 1e9]) {
  FK.petals(g, 0, { n }); FK.motes(g, 0, { n }); FK.motes(g, 0, { n, soft: true });
  FK.splash(g, 0, 0, 0, 0.5, { rings: n, drops: n });
}`;
  const r = spawnSync(process.execPath, ['-e', code], { timeout: 4000, encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.error ? String(r.error.message) : r.stderr);
});

test('rail: arc-length queries past 1e150 still reach the far end of a long rail', () => {
  const R = rail([[1e150, 0], [-1e150, 0]]);
  assert.strictEqual(R.len, 2e150);
  const a = R.at(1.5e150), p = R.place(1.5e150, 1e149);
  assert.ok(Math.abs(a[0] - (-5e149)) < 1e149 && a[1] === 0);
  assert.ok(Math.abs(p.x - (-5e149)) < 1e149 && Math.abs(p.a - Math.PI) < 1e-9);
  assert.ok(Math.abs(R.dAt(0) - 1e150) < 1e9);
});
