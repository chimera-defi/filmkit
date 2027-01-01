// node --test: auto/clipfx/endcard/verbs edge cases (duration, progress, empty input, state restore) and valid output
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
const load = path => new Function(fs.readFileSync(path, 'utf8'))();
load('filmkit/rig/rig.js');
for (const h of ['auto', 'clipfx', 'endcard', 'verbs']) load(`filmkit/helpers/${h}.js`);

function mkCtx(init = {}) {
  const state = { font: '10px sans-serif', globalAlpha: 1, fillStyle: '#000', strokeStyle: '#000', lineWidth: 1,
    textAlign: 'start', textBaseline: 'alphabetic', imageSmoothingQuality: 'low', ...init };
  const props = new Set(Object.keys(state)), stack = [], ops = [];
  const g = new Proxy({}, {
    get(_, k) {
      if (props.has(k)) return state[k];
      if (k === 'canvas') return {};
      if (k === 'measureText') return s => ({ width: s.length * parseFloat((state.font.match(/([\d.]+)px/) || [0, 10])[1]) * 0.55 });
      if (k === 'save') return () => { stack.push({ ...state }); ops.push(['save']); };
      if (k === 'restore') return () => { Object.assign(state, stack.pop()); ops.push(['restore']); };
      return (...a) => { ops.push([k, ...a]); };
    },
    set(_, k, v) { if (props.has(k)) state[k] = v; return true; },
  });
  return { g, state, stack, ops };
}
const draws = c => c.ops.filter(o => o[0] === 'drawImage');
const texts = c => c.ops.filter(o => o[0] === 'fillText').map(o => [o[1], o[2], o[3]]);

test('endcard restores every context property, including font measured during layout', () => {
  Object.assign(FK, { W: 1920, H: 1080, TL: { duration: 10 } });
  const c = mkCtx({ font: '16px monospace', fillStyle: '#123456', globalAlpha: .7, textAlign: 'center', textBaseline: 'top' });
  FK.endcard(c.g, 9.5, { seconds: 4, lines: ['Film: Claude Sonnet 5.5', 'Art: GPT Image 2'] });
  assert.strictEqual(c.state.font, '16px monospace');
  assert.strictEqual(c.state.fillStyle, '#123456');
  assert.strictEqual(c.state.globalAlpha, .7);
  assert.strictEqual(c.state.textAlign, 'center');
  assert.strictEqual(c.state.textBaseline, 'top');
  assert.strictEqual(c.stack.length, 0);
});

test('endcard draws nothing for zero/negative timeline or card durations', () => {
  for (const [D, T, o] of [[0, .1, { seconds: 4 }], [-2, 0, { seconds: 4 }], [10, 10.1, { seconds: 0 }], [10, 11.1, { seconds: -1 }], [10, NaN, { seconds: 4 }], [10, Infinity, { seconds: 4 }]]) {
    FK.TL = { duration: D };
    const c = mkCtx();
    FK.endcard(c.g, T, o);
    assert.strictEqual(c.ops.filter(x => x[0] === 'fillText' || x[0] === 'fillRect').length, 0, `D=${D} T=${T} o=${JSON.stringify(o)}`);
  }
  FK.TL = { duration: 10 };
});

test('endcard ignores empty credit/title text instead of drawing blank rows', () => {
  FK.TL = { duration: 10 };
  const base = mkCtx(); FK.endcard(base.g, 9.5, { seconds: 4, lines: [] });
  for (const lines of [[''], ['   '], ['', '  ', '']]) {
    const c = mkCtx(); FK.endcard(c.g, 9.5, { seconds: 4, lines });
    assert.deepStrictEqual(texts(c), texts(base), `lines=${JSON.stringify(lines)}`);
    assert.ok(!texts(c).some(t => !String(t[0]).trim()));
  }
  const noTitle = mkCtx(); FK.endcard(noTitle.g, 9.5, { seconds: 4, title: '', lines: [] });
  assert.ok(!texts(noTitle).some(t => !String(t[0]).trim()));
  assert.strictEqual(texts(noTitle)[0][0], 'Chimeric Labs');
  const noSite = mkCtx(); FK.endcard(noSite.g, 9.5, { seconds: 4, site: '', lines: [] });
  assert.ok(!texts(noSite).some(t => !String(t[0]).trim()));
});

test('verbs ride clamps shot progress outside 0..1', () => {
  const o = { h: 400, dir: 1, u: .5, W: 1920 };
  assert.strictEqual(FK.verbs.pose('ride', 1, { ...o, u: 2 }).dx, FK.verbs.pose('ride', 1, { ...o, u: 1 }).dx);
  assert.strictEqual(FK.verbs.pose('ride', 1, { ...o, u: -1 }).dx, FK.verbs.pose('ride', 1, { ...o, u: 0 }).dx);
});

test('verbs ride with an empty wheel list draws no spokes or bell and leaves ctx untouched', () => {
  const calls = [];
  FK.img = () => ({ el: { naturalWidth: 300, naturalHeight: 500 } });
  FK.sprite = (...a) => calls.push(a);
  const c = mkCtx();
  FK.verbs.draw(c.g, 's1_subj', 900, 800, 1.2, { motion: 'ride', k: .8, dir: 1, u: .5, W: 1920, wheels: [] });
  assert.strictEqual(calls.length, 1);
  assert.ok(!c.ops.some(o => o[0] === 'stroke' || o[0] === 'arc' || o[0] === 'save'));
});

test('clipfx track returns a finite origin for an empty point list and still interpolates normally', () => {
  assert.deepStrictEqual(FK.clipfx.track([], 5), [0, 0]);
  assert.deepStrictEqual(FK.clipfx.track(null, 5), [0, 0]);
  const keys = [[0, 40, 120], [71, 608, 120]];
  assert.deepStrictEqual(FK.clipfx.track(keys, -1), [40, 120]);
  assert.deepStrictEqual(FK.clipfx.track(keys, 35.5), [324, 120]);
  assert.deepStrictEqual(FK.clipfx.track(keys, 100), [608, 120]);
});

test('clipfx breathe clamps k to 0..1, ignores empty boxes, survives cw <= 0 and restores state', () => {
  const P = { s: 2, el: { __id: 'frame0' }, pt: (x, y) => [100 + x * 2, 200 + y * 2] };
  const run = (box, o, t = 0) => { const c = mkCtx({ imageSmoothingQuality: 'medium' }); FK.clipfx.breathe(c.g, 'take', P, box, t, o); return c; };
  assert.deepStrictEqual(draws(run([180, 200, 460, 322], { amp: 16, k: 2 })), draws(run([180, 200, 460, 322], { amp: 16, k: 1 })));
  assert.deepStrictEqual(draws(run([180, 200, 460, 322], { amp: 16, k: -1 })), draws(run([180, 200, 460, 322], { amp: 16, k: 0 })));
  for (const [box, o] of [[[10, 10, 10, 30], {}], [[10, 30, 40, 10], {}], [[0, 0, 20, 20], { cw: 0 }], [[0, 0, 20, 20], { cw: -3 }]]) {
    const c = run(box, o);
    assert.strictEqual(draws(c).length, 0, `box=${JSON.stringify(box)} o=${JSON.stringify(o)}`);
    assert.strictEqual(c.state.imageSmoothingQuality, 'medium');
    assert.strictEqual(c.stack.length, 0);
  }
  const ok = run([180, 200, 460, 322], { amp: 16 }, 0.6);
  assert.ok(draws(ok).length > 0);
  assert.strictEqual(ok.state.imageSmoothingQuality, 'medium');
  assert.strictEqual(ok.stack.length, 0);
});

test('clipfx breathe draws narrow boxes and never redraws past the box right edge', () => {
  const P = { s: 2, el: { __id: 'frame0' }, pt: (x, y) => [100 + x * 2, 200 + y * 2] };
  const run = (box) => { const c = mkCtx(); FK.clipfx.breathe(c.g, 'take', P, box, 0.08, { amp: 5, k: 1 }); return draws(c); };
  const narrow = run([10, 10, 12, 30]);
  assert.ok(narrow.length > 0, 'narrow box drew nothing');
  for (const box of [[10, 10, 12, 30], [10, 10, 110, 30]]) {
    for (const a of run(box)) {
      assert.ok(a[2] >= box[0] && a[2] + a[4] <= box[2] + 1e-9, `source x ${a[2]} w ${a[4]} box ${box}`);
      assert.ok(a[6] >= 100 + box[0] * 2 && a[6] + a[8] <= 100 + box[2] * 2 + 1e-9, `dest x ${a[6]} w ${a[8]} box ${box}`);
    }
  }
});

test('clipfx breathe clamps column displacement so bands never flip past the box', () => {
  const P = { s: 2, el: { __id: 'frame0' }, pt: (x, y) => [100 + x * 2, 200 + y * 2] };
  for (const [box, amp] of [[[10, 10, 12, 16], 5], [[10, 10, 20, 22], 20], [[10, 10, 20, 22], -20]]) {
    const c = mkCtx(); FK.clipfx.breathe(c.g, 'take', P, box, 0, { k: 1, amp });
    for (const a of draws(c)) {
      assert.ok(a[9] >= 0 && a[5] > 0, `dest height ${a[9]}`);
      assert.ok(a[7] >= 200 + box[1] * 2 - 1e-9 && a[7] + a[9] <= 200 + box[3] * 2 + 1e-9, `dest y ${a[7]} h ${a[9]} box ${box}`);
    }
  }
});

test('clipfx breathe advances columns for sub-pixel cw instead of hanging', () => {
  const P = { s: 2, el: { __id: 'frame0' }, pt: (x, y) => [100 + x * 2, 200 + y * 2] };
  for (const cw of [Number.MIN_VALUE, 1e-9, 0.5]) {
    const c = mkCtx({ imageSmoothingQuality: 'medium' });
    FK.clipfx.breathe(c.g, 'take', P, [180, 200, 460, 322], 0.08, { amp: 16, k: 1, cw });
    assert.ok(draws(c).length > 0, `cw=${cw}`); assert.strictEqual(c.stack.length, 0);
  }
});

test('clipfx breathe and track reject non-finite inputs instead of hanging or drawing NaN', () => {
  const P = { s: 2, el: { __id: 'frame0' }, pt: (x, y) => [100 + x * 2, 200 + y * 2] };
  const run = (box, o, t = 0) => { const c = mkCtx({ imageSmoothingQuality: 'medium' }); FK.clipfx.breathe(c.g, 'take', P, box, t, o); return c; };
  for (const box of [[0, 0, Infinity, 10], [-Infinity, 0, 10, 10], [0, 0, 10, Infinity], [0, -Infinity, 10, 10], [NaN, 0, 10, 10]]) {
    const c = run(box, {});
    assert.strictEqual(draws(c).length, 0, `box=${String(box)}`);
    assert.strictEqual(c.state.imageSmoothingQuality, 'medium');
    assert.strictEqual(c.stack.length, 0);
  }
  for (const o of [{ amp: NaN }, { amp: Infinity }, { k: NaN }, { ym: NaN }, { hz: NaN }, { cw: Infinity }]) {
    const c = run([180, 200, 460, 322], { amp: 16, ...o }, 0.6);
    assert.ok(draws(c).every(args => args.filter(v => typeof v === 'number').every(Number.isFinite)), `o=${JSON.stringify(o)}`);
    assert.strictEqual(c.state.imageSmoothingQuality, 'medium');
    assert.strictEqual(c.stack.length, 0);
  }
  assert.deepStrictEqual(FK.clipfx.track([[0, 40, 120], [71, NaN, 120]], 10), [40, 120]);
  assert.deepStrictEqual(FK.clipfx.track([[NaN, 40, 120]], 10), [0, 0]);
  assert.deepStrictEqual(FK.clipfx.track([[0, 40, 120], [71, 608, 120]], NaN), [0, 0]);
  assert.deepStrictEqual(FK.clipfx.track([null, [0, 40, 120]], -1), [40, 120]);
});

test('auto gait with zero/negative seconds keeps a finite forward walk, and clamps progress passed to verbs', () => {
  const manifest = { images: { wneg_plate: {}, wneg2_plate: {}, v_plate: {}, v_subj: {} },
    cycles: { gait_walk: { frames: [0, 1, 2, 3, 4, 5, 6, 7], n: 8, stride: 300 } }, clips: {} };
  global.XMLHttpRequest = class { open() {} send() { this.responseText = JSON.stringify(manifest); } };
  const im300 = { naturalWidth: 300, naturalHeight: 200 }, imSubj = { naturalWidth: 300, naturalHeight: 500 };
  const shots = {}, sprites = [], g = new Proxy({}, { get: (_, k) => k === 'canvas' ? {} : () => g, set: () => true });
  Object.assign(FK, { W: 1920, H: 1080, LIGHT: { day: {} }, shot: d => { shots[d.id] = d; },
    A: { gait_walk: { frames: Array(8).fill(im300), m: {} } },
    img: id => ({ el: id.endsWith('_subj') ? imSubj : im300 }),
    camera: () => ({ layer: (d, fn) => fn(g) }), shadow: () => {}, plate: () => {}, clip: () => {}, haze: () => {}, motes: () => {},
    petals: () => {}, shafts: () => {}, grade: () => {}, vignette: () => {}, blurred: () => {},
    sprite: (g_, id, x, y, o) => sprites.push({ id, x, y, o }) });
  for (const [id, dir] of [['wneg', 1], ['wneg2', -1]]) {
    FK.auto({ id, seconds: -5, camera: { move: 'drift', amount: .5 }, subject: { motion: 'walk', dir, pace: .9, x: .3, y: .9, h: .4 } });
    sprites.length = 0;
    shots[id].draw(g, 1, 1 / -5, FK);
    const x0 = .3 * 1920, x1 = sprites.at(-1).x;
    assert.ok(Number.isFinite(x1), `${id} x finite`);
    assert.ok(dir > 0 ? x1 > x0 : x1 < x0, `${id} walks forward relative to dir`);
  }
  const realVerbs = FK.verbs; let seenU;
  FK.verbs = { names: ['ride'], draw: (g_, id, x, y, t, o) => { seenU = o.u; } };
  try {
    FK.auto({ id: 'v', seconds: 4, camera: { move: 'push', amount: 1 }, fx: [], subject: { motion: 'ride', dir: 1, x: .5, y: .9, h: .5 } });
    shots.v.draw(g, 1, 2, FK); assert.strictEqual(seenU, 1);
    shots.v.draw(g, 1, -1, FK); assert.strictEqual(seenU, 0);
  } finally { FK.verbs = realVerbs; }
});
