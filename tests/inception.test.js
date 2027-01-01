// node --test: the Inception-City fold algebra port and the "inception" city helper draw against a ctx stub
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
new Function(fs.readFileSync('filmkit/helpers/inception.js', 'utf8'))();
const I = FK.inception;
const fold = (o = {}) => ({ hx: 0, hz: 0, nx: 0, nz: 1, angle: Math.PI / 2, radius: 100, ...o });
const map = (folds, fx, fz, h = 0) => {
  const p = { x: fx, y: h, z: fz };
  const basis = [{ x: 1, y: 0, z: 0 }, { x: 0, y: 1, z: 0 }, { x: 0, y: 0, z: 1 }];
  I.foldPoint(folds, fx, fz, p, basis);
  return { p, basis };
};
const near = (a, b, eps = 1e-6) => assert.ok(Math.abs(a - b) < eps, `${a} != ${b}`);

test('fold algebra: behind the hinge, 90 and 180 degree curls, negative curl', () => {
  const behind = map([fold()], 40, -10, 7).p;
  assert.deepStrictEqual(behind, { x: 40, y: 7, z: -10 });
  const R = 100, L = R * Math.PI / 2, wall = map([fold({ radius: R })], 5, L + 30);
  near(wall.p.x, 5); near(wall.p.y, R + 30); near(wall.p.z, R); near(wall.basis[1].z, -1);
  const top = map([fold({ angle: Math.PI, radius: R })], 0, L * 2 + 50);
  near(top.p.y, 2 * R); near(top.p.z, -50); near(top.basis[1].y, -1);
  const down = map([fold({ angle: -Math.PI / 2, radius: 50 })], 0, 50 * Math.PI / 2 + 10).p;
  near(down.y, -60); near(down.z, 50);
});

test('fold algebra: continuous at the hinge and curl end, isometric on the street', () => {
  const f = [fold({ angle: 2.3, radius: 70 })], L = 70 * 2.3;
  for (const z of [0, L]) {
    const a = map(f, 3, z - 1e-4, 12).p, b = map(f, 3, z + 1e-4, 12).p;
    assert.ok(Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) < 1e-3);
  }
  const fs = I.sortFolds([
    { ...fold({ hz: 300, angle: 1.4, radius: 40 }), id: 1 },
    { ...fold({ angle: Math.PI, radius: 60 }), id: 2 },
    { ...fold({ hz: -50, nz: -1, angle: -0.8, radius: 30 }), id: 3 },
  ]);
  const step = 0.01;
  for (const [fx, fz] of [[10, 30], [70, 120], [-20, 400], [55, 320], [5, -80]]) {
    const a = map(fs, fx, fz).p, bx = map(fs, fx + step, fz).p, bz = map(fs, fx, fz + step).p;
    near(Math.hypot(bx.x - a.x, bx.y - a.y, bx.z - a.z), step, 1e-4);
    near(Math.hypot(bz.x - a.x, bz.y - a.y, bz.z - a.z), step, 1e-4);
  }
});

test('fold algebra: nested folds sort far first; crossing folds cut the corner', () => {
  const nearF = { ...fold({ hz: 100, radius: 30 }), id: 1 }, farF = { ...fold({ hz: 300, radius: 30 }), id: 2 };
  assert.deepStrictEqual(I.sortFolds([nearF, farF]).map(f => f.id), [2, 1]);
  const basis = map(I.sortFolds([nearF, farF]), 0, 1000).basis;
  near(basis[1].y, -1); near(basis[2].z, -1);
  const north = { ...fold({ hz: 100, radius: 20 }), id: 1 };
  const east = { ...fold({ hx: 100, nx: 1, nz: 0, radius: 20 }), id: 2 };
  const both = map([north, east], 400, 400).p, only = map([north], 400, 400).p;
  near(both.x, only.x); near(both.y, only.y); near(both.z, only.z);
  assert.ok(map([north, east], 400, 0).p.y > 100);
});

test('city helper: draws a lit folded skyline, changes with time, stays deterministic', () => {
  FK.W = 640; FK.H = 360;
  const grad = { addColorStop() {} }, calls = [];
  const g = new Proxy({}, {
    get(_, k) {
      if (k === 'canvas') return {};
      if (k === 'createLinearGradient' || k === 'createRadialGradient') return () => grad;
      return (...a) => { calls.push([k, ...a]); return g; };
    },
    set() { return true; },
  });
  const folds = a => [{ hx: 0, hz: 126, nx: 0, nz: 1, angle: a, radius: 64 },
    { hx: -126, hz: 0, nx: -1, nz: 0, angle: a * 0.5, radius: 44 }];
  const run = (a) => { calls.length = 0; I.city(g, a, { seed: 7, folds: folds(a) }); return calls.length; };
  const n0 = run(0.6), n1 = run(2.4);
  assert.ok(n0 > 800, `only ${n0} draw calls`);
  assert.ok(n1 > 800);
  assert.ok(calls.filter(c => c[0] === 'fill').length > 400);
  calls.length = 0; I.city(g, 2.4, { seed: 7, folds: folds(2.4) });
  assert.strictEqual(calls.length, n1);
  calls.length = 0; I.city(g, 2.4, { seed: 7, folds: folds(2.4), sky: false, creases: false });
  assert.ok(calls.length > 300 && calls.every(c => c[0] !== 'arc'));
});

test('city helper: zero or out-of-range fov never emits non-finite coordinates', () => {
  FK.W = 640; FK.H = 360;
  const grad = { addColorStop() {} }, calls = [];
  const g = new Proxy({}, {
    get(_, k) {
      if (k === 'canvas') return {};
      if (k === 'createLinearGradient' || k === 'createRadialGradient') return () => grad;
      return (...a) => { calls.push([k, ...a]); return g; };
    },
    set() { return true; },
  });
  const folds = [{ hx: 0, hz: 126, nx: 0, nz: 1, angle: 1.2, radius: 60 }];
  for (const fov of [0, -30, 180, NaN]) {
    calls.length = 0; I.city(g, 1.5, { seed: 7, folds, cam: { fov } });
    for (const c of calls) for (const v of c) if (typeof v === 'number') assert.ok(Number.isFinite(v), `fov ${fov}: ${c}`);
  }
});

test('city helper: malformed options, cameras and folds stay finite and restore the canvas', () => {
  FK.W = 640; FK.H = 360;
  const grad = { addColorStop() {} }, bad = [];
  let saves = 0, restores = 0;
  const g = new Proxy({}, {
    get(_, k) {
      if (k === 'canvas') return {};
      if (k === 'createLinearGradient' || k === 'createRadialGradient') return () => grad;
      if (k === 'save') return () => { saves++; };
      if (k === 'restore') return () => { restores++; };
      return (...a) => { for (const v of a) if (typeof v === 'number' && !Number.isFinite(v)) bad.push([k, ...a]); return g; };
    },
    set() { return true; },
  });
  const ok = { hx: 0, hz: 126, nx: 0, nz: 1, angle: 1.2, radius: 60 };
  const cases = [null, { look: 'constructor' }, { look: '__proto__' }, { look: 'toString' },
    { seed: Symbol('s') }, { folds: 42 }, { folds: () => 'nope' },
    { folds: [ok, null, { ...ok, angle: NaN }, { ...ok, radius: 0 }, { ...ok, radius: Infinity }] },
    { cam: { pos: [NaN, 46, -145], target: [Infinity, 42, 105], roll: Infinity } },
    { cam: 'x', look: 'dusk', folds: ok }];
  for (const o of cases) {
    saves = 0; restores = 0; bad.length = 0;
    assert.doesNotThrow(() => I.city(g, 1.5, o));
    assert.strictEqual(saves, restores);
    assert.deepStrictEqual(bad, [], JSON.stringify(typeof o === 'object' && o ? Object.keys(o) : o));
  }
  const p = { x: 0, y: 0, z: 10 }, basis = [{ x: 0, y: 1, z: 0 }];
  I.foldPoint([ok, { ...ok, radius: NaN }, { ...ok, angle: NaN }], 0, 10, p, basis);
  assert.ok([p.x, p.y, p.z, basis[0].x, basis[0].y, basis[0].z].every(Number.isFinite));
  assert.deepStrictEqual(I.sortFolds(42), []);
});

test('city helper: straight-down and eye-at-target cameras still span the frame', () => {
  FK.W = 640; FK.H = 360;
  const grad = { addColorStop() {} }, calls = [];
  const g = new Proxy({}, {
    get(_, k) {
      if (k === 'canvas') return {};
      if (k === 'createLinearGradient' || k === 'createRadialGradient') return () => grad;
      return (...a) => { calls.push([k, ...a]); return g; };
    },
    set() { return true; },
  });
  const folds = [{ hx: 0, hz: 126, nx: 0, nz: 1, angle: 1.2, radius: 60 }];
  for (const cam of [{ pos: [0, 120, 0], target: [0, 0, 0] }, { pos: [0, 40, -120], target: [0, 40, -120] }]) {
    calls.length = 0; I.city(g, 1.5, { seed: 7, folds, cam });
    const xs = new Set();
    for (const c of calls) {
      if (c[0] === 'lineTo' || c[0] === 'moveTo') xs.add(Math.round(c[1]));
      for (const v of c) if (typeof v === 'number') assert.ok(Number.isFinite(v), `${JSON.stringify(cam)}: ${c}`);
    }
    assert.ok(xs.size > 50, `${JSON.stringify(cam)}: only ${xs.size} distinct x`);
  }
});

test('city helper: crease lines span the full city sheet', () => {
  FK.W = 640; FK.H = 640;
  const grad = { addColorStop() {} };
  const run = creases => {
    const calls = [];
    const g = new Proxy({}, {
      get(_, k) {
        if (k === 'canvas') return {};
        if (k === 'createLinearGradient' || k === 'createRadialGradient') return () => grad;
        return (...a) => { calls.push([k, ...a]); return g; };
      },
      set() { return true; },
    });
    I.city(g, 0, { seed: 527, folds: [{ hx: 126, hz: 0, nx: 1, nz: 0, angle: 1.2, radius: 60 }],
      cam: { pos: [0, 500, 0], target: [0, 0, 0], fov: 120 }, sky: false, creases });
    return calls;
  };
  const plain = run(false), extra = run(true).slice(plain.length);
  const ys = extra.filter(c => c[0] === 'moveTo' || c[0] === 'lineTo').map(c => c[2]);
  assert.ok(ys.length > 10, `only ${ys.length} crease points`);
  const focal = (FK.H / 2) / Math.tan((120 * Math.PI / 180) / 2);
  const farY = FK.H / 2 - focal * 462 / (500 - 0.35);
  assert.ok(Math.min(...ys) <= farY + 1, `crease stops at y=${Math.min(...ys)}, far edge y=${farY}`);
});

test('city helper: oblique crease lines stay inside the city sheet', () => {
  FK.W = 640; FK.H = 640;
  const grad = { addColorStop() {} };
  const run = creases => {
    const calls = [];
    const g = new Proxy({}, {
      get(_, k) {
        if (k === 'canvas') return {};
        if (k === 'createLinearGradient' || k === 'createRadialGradient') return () => grad;
        return (...a) => { calls.push([k, ...a]); return g; };
      },
      set() { return true; },
    });
    const n = Math.hypot(1, 0.2);
    I.city(g, 0, { seed: 527, folds: [{ hx: 0, hz: 168, nx: 1 / n, nz: 0.2 / n, angle: 0.6, radius: 80 }],
      cam: { pos: [0, 500, 0], target: [0, 0, 0], fov: 120 }, sky: false, creases });
    return calls.filter(c => c[0] === 'moveTo' || c[0] === 'lineTo').map(c => [c[1], c[2]]);
  };
  const plain = run(false).length, extra = run(true).slice(plain);
  assert.ok(extra.length > 5, `only ${extra.length} crease points`);
  const focal = (FK.H / 2) / Math.tan((120 * Math.PI / 180) / 2), s = focal / (500 - 0.35);
  for (const [x, y] of extra) {
    assert.ok(x >= FK.W / 2 - 315 * s - 1 && x <= FK.W / 2 + 315 * s + 1, `crease x=${x} outside sheet`);
    assert.ok(y >= FK.H / 2 - 462 * s - 1 && y <= FK.H / 2 + 126 * s + 1, `crease y=${y} outside sheet`);
  }
});

test('city helper: crease lines are clipped to the near plane, not cut short', () => {
  FK.W = 640; FK.H = 360;
  const grad = { addColorStop() {} };
  const run = creases => {
    const calls = [];
    const g = new Proxy({}, {
      get(_, k) {
        if (k === 'canvas') return {};
        if (k === 'createLinearGradient' || k === 'createRadialGradient') return () => grad;
        return (...a) => { calls.push([k, ...a]); return g; };
      },
      set() { return true; },
    });
    I.city(g, 0, { seed: 527, folds: [{ hx: 0, hz: 0, nx: 1, nz: 0, angle: 0.5, radius: 50 }],
      cam: { pos: [0.5, 0.35, -50], target: [0.5, 0.35, 100] }, sky: false, creases });
    return calls.filter(c => c[0] === 'moveTo' || c[0] === 'lineTo').map(c => [c[1], c[2]]);
  };
  const extra = run(true).slice(run(false).length);
  assert.ok(extra.length > 4, `only ${extra.length} crease points`);
  assert.ok(Math.min(...extra.map(p => p[0])) < 150, `crease clipped early at x=${Math.min(...extra.map(p => p[0]))}`);
});
