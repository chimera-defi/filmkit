// node --test: paper-theatre draws the same canvas calls every run, in any scene order.
// BASELINE holds hashes captured from the unchanged style file; only the sheet clipFn alpha-leak
// fix (boats/insert/finish) changes original scene hashes, and negDrips records the negative-time
// kerbDrips wrap fix.
const test = require('node:test'), assert = require('node:assert'), crypto = require('crypto'), fs = require('fs');
const SRC = fs.readFileSync('filmkit/styles/paper_theatre/paper.js', 'utf8');
const core = require('../filmkit/canvas/core.js');
const T = [0, 0.4, 1.3, 7.9];

const makeCtx = calls => {
  const props = { globalAlpha: 1, fillStyle: '#000', strokeStyle: '#000', lineWidth: 1,
    shadowColor: 'transparent', shadowOffsetX: 0, shadowOffsetY: 0, shadowBlur: 0, lineCap: 'butt',
    globalCompositeOperation: 'source-over', filter: 'none' };
  let g;
  g = new Proxy(props, {
    get(t, k) {
      if (k in t) return t[k];
      if (k === 'canvas') return { width: 1920, height: 1080 };
      if (k === 'createPattern') return () => ({ pattern: true }); // cached, not a per-frame draw
      if (k === 'measureText') return s => ({ width: String(s).length * 8 });
      if (k === 'createLinearGradient' || k === 'createRadialGradient') return (...a) => { calls.push([k, ...a]); return { addColorStop() {} }; };
      return (...a) => {
        if ((k === 'arc' || k === 'ellipse') && (a[2] < 0 || a[3] < 0)) throw new Error('negative radius in ' + k);
        calls.push([k, ...a.map(v => (typeof v === 'object' && v ? '[obj]' : v))]); return g;
      };
    },
    set(t, k, v) { t[k] = v; calls.push(['set:' + k, typeof v === 'object' && v ? '[obj]' : v]); return true; },
  });
  return g;
};
const load = () => {
  const fibre = makeCtx([]);
  const FK = Object.assign({}, core, { W: 1920, H: 1080, scale: 1,
    mk: (w, h) => ({ width: w, height: h, getContext: () => fibre }),
    rgb: c => [1, 3, 5].map(i => parseInt(c.length < 5 ? c[(i + 1) >> 1].repeat(2) : c.substr(i, 2), 16)),
    blurred: (g, px, fn) => fn(g), grade: () => {}, vignette: () => {} });
  global.window = { FK };
  new Function(SRC)();
  return global.window.PAPER;
};
const SCENES = {
  sky: (g, P, T) => { for (const t of T) { P.sky(g, t); P.sky(g, t, { warm: true }); } },
  town: (g, P) => { P.rooftops(g, -200, 1500, 700); P.houses(g, -240, 1500, 760); },
  street: (g, P, T) => { for (const t of T) P.kerbAndGutter(g, -200, 1600, 740, 260, t); },
  weather: (g, P, T) => { for (const t of T) { P.rain(g, t); P.rainRings(g, 0, 1600, 800, 260, t); P.kerbDrips(g, -100, 1700, 100, t); } },
  negDrips: (g, P) => { for (const t of [-2.2, -0.7, -0.05]) P.kerbDrips(g, -100, 1700, 100, t); },
  weatherBig: (g, P) => { for (const t of [123.4, 1000.7]) { P.rain(g, t); P.rainRings(g, 0, 1600, 800, 260, t); P.kerbDrips(g, -100, 1700, 100, t); } },
  boats: (g, P, T) => { for (const kind of ['news', 'blue', 'yellow']) for (const t of T) P.boat(g, 500, 800, { kind, t, sink: t / 8, wet: t / 4 }); },
  child: (g, P, T) => {
    for (const mode of ['stand', 'walk', 'stop', 'stamp', 'hop']) for (const t of T) P.boots(g, 500, 900, t, { mode, phase: t * 2, actionT: t % 1, showHood: t > 1 });
    for (const t of T) P.umbrella(g, 500, 800, { t, shieldAmt: t / 8, closeAmt: t / 9, showHandle: true });
  },
  bike: (g, P, T) => { for (const t of T) P.bike(g, 1400, 1200, { dist: t * 200 }); },
  splash: (g, P) => { for (const dt of [-0.3, -0.1, 0, 0.1, 0.3, 0.5]) { P.splash(g, 500, 800, dt); P.splash(g, 500, 800, dt, { shield: true }); } },
  patter: (g, P) => { for (const dt of [-0.1, 0.05, 0.2, 0.5, 0.9, 1.2]) P.canopyPatter(g, 300, 200, 700, 600, 800, dt); },
  hand: (g, P, T) => { for (const side of ['left', 'right']) for (const t of T) P.hand(g, 500, 600, { side, rot: t / 10, open: t / 8 }); },
  insert: (g, P, T) => { for (const t of T) P.blurredStreetBg(g, t); for (const t of T) P.counter(g, { sunk: [t / 8, 0.4, t / 3] }); },
  finish: (g, P) => {
    P.grade(g); P.grade(g, { warm: true });
    for (const stage of ['sheet', 'half', 'triangle', 'boat']) for (const kind of ['blue', 'yellow', 'news']) P.foldPaper(g, 700, 700, { kind, stage, settle: 0.05, rot: 0.1 });
  },
  finale: (g, P, T) => { for (const t of T) { P.gull(g, 900, 300, t, { wingPhase: t }); P.canalWater(g, 0, 1920, 900, 400, t); P.canalWater(g, 0, 1920, 900, 400, t, { warm: true, sunX: 900 }); } },
};
const BASELINE = {
  sky: '8e1839ccaa504208', town: '393dd04dfa30b9fb', street: '94b42613408fbd22',
  weather: '7ac95621f1726881', boats: 'f3317da7a86fc9e4', child: 'd733522698849553',
  bike: '5e4e87110a3d6ffd', splash: 'fb4eb558f3e34032', patter: '56e2bf0d6c24bc5a',
  hand: 'db9b6d55e7de6391', insert: '294e108ea15861d7', finish: '2d803da3c9fafc1c',
  finale: 'ef4662bd14a4356f',
};
const EXPECTED = {
  ...BASELINE,
  boats: '21992d05af9d3578', insert: 'cf45d84f74f3fad2', finish: '795a8056055472f5',
  negDrips: 'f78d5a6e910e178f', weatherBig: 'c7d1c835820ff3b8',
};
// Numbers are rounded before hashing: Math results differ in the last bits between Node versions.
const record = (P, draw) => {
  const calls = [], g = makeCtx(calls);
  draw(g, P, T);
  let depth = 0, min = 0;
  for (const c of calls) { if (c[0] === 'save') depth++; else if (c[0] === 'restore') { depth--; if (depth < min) min = depth; } }
  assert.strictEqual(depth, 0, 'unbalanced save/restore');
  assert.ok(min >= 0, 'restore without save');
  for (const c of calls) for (let i = 1; i < c.length; i++) {
    const v = c[i];
    assert.ok(typeof v !== 'number' || Number.isFinite(v), 'non-finite canvas arg: ' + JSON.stringify(c));
    assert.ok(typeof v !== 'string' || !/NaN|Infinity|undefined/.test(v), 'bad canvas arg: ' + JSON.stringify(c));
  }
  return { hash: crypto.createHash('sha256').update(JSON.stringify(calls, (k, v) => (typeof v === 'number' ? Math.round(v * 1e4) / 1e4 : v))).digest('hex').slice(0, 16), calls };
};

test('every scene keeps its canvas-call hash', () => {
  const P = load();
  for (const [name, draw] of Object.entries(SCENES)) assert.strictEqual(record(P, draw).hash, EXPECTED[name], name);
});

test('scene order and a fresh module never change the calls (no state carried across frames)', () => {
  const P = load(), first = {};
  for (const [name, draw] of Object.entries(SCENES)) first[name] = record(P, draw).hash;
  for (const name of Object.keys(SCENES).reverse()) assert.strictEqual(record(P, SCENES[name]).hash, first[name], name + ' after other scenes');
  assert.strictEqual(record(load(), SCENES.sky).hash, EXPECTED.sky, 'fresh module');
});

test('the style uses no random, clock or timer source', () => {
  assert.doesNotMatch(SRC, /Math\.random\s*\(|Date\.now\s*\(|new\s+Date|performance\.now\s*\(|set(?:Timeout|Interval)\s*\(/);
});

test('kerbDrips wraps negative time through the full swell/fall cycle', () => {
  const P = load(), FK = global.window.FK, period = 1.4 + FK.hash(0, 681) * 1.1;
  const alphas = new Set();
  for (let k = 0; k < 20; k++) {
    const calls = [], g = makeCtx(calls);
    P.kerbDrips(g, 100, 500, 100, -4 * period + k * period / 20, { n: 1 });
    for (const c of calls) if (c[0] === 'set:globalAlpha') alphas.add(c[1]);
  }
  assert.ok(alphas.has(0.78) && alphas.has(0.72), 'expected both swell (0.78) and falling (0.72) drips');
});

test('a clipping detail cannot leak its globalAlpha into the fibre overlay', () => {
  const P = load(), calls = [], g = makeCtx(calls);
  P.sheet(g, [[0, 0], [100, 0], [100, 100], [0, 100]], '#ffffff', {
    amp: 0, clipFn: c => { c.globalAlpha *= 0.42; c.fillRect(0, 0, 1, 1); },
  });
  const alphas = calls.filter(c => c[0] === 'set:globalAlpha').map(c => c[1]);
  assert.ok(alphas.length >= 2 && Math.abs(alphas[alphas.length - 1] - 0.28) < 1e-9, 'fibre alpha: ' + alphas);
});

test('degenerate inputs stay finite and balanced (no NaN reaching the canvas)', () => {
  const P = load(), draw = (g, P) => {
    P.polyPath(g, P.arcPoly(0, 0, 10, 10, 0, Math.PI, 0));
    P.rain(g, 0, { rect: [0, 0, 0, 0] });
    P.rain(g, NaN, { rect: [NaN, 0, 0, NaN] });
    P.rainRings(g, 0, 100, 100, NaN, 0, { period: 0 });
    P.rainRings(g, 0, 100, 100, 50, NaN, { period: 1.35 });
    P.bike(g, 1400, 1200, { r: 0, dist: 200 });
    P.bike(g, 1400, 1200, { r: NaN, dist: NaN });
    P.splash(g, 500, 800, -0.18, { dur: 0 });
    P.splash(g, 500, 800, 0, { shield: true, shieldOffset: [NaN, NaN], clipBotY: NaN });
    P.canalWater(g, 0, 100, 0, 0, 0, { warm: true, sunX: 50 });
    P.canalWater(g, 0, 100, 0, NaN, NaN, { warm: true, sunX: NaN });
    P.houses(g, 0, 400, 300, 400, { scaleH: 0 });
    P.houses(g, 0, 400, 300, 400, { scaleH: -100 });
    P.houses(g, 0, 400, 300, 400, { scaleH: Infinity });
    P.houses(g, 0, 400, NaN, 400, { scaleH: NaN });
    P.sky(g, NaN, { x0: NaN, x1: Infinity, horizonY: NaN });
    P.jitter([[0, 0], [10, 0]], 1, 2, 0);
    P.jitter([[0, 0], [Infinity, 0]], 1, 2, 18);
    P.jitter([[0, 0], [10, 0]], 1, NaN, 18);
    P.tornStrip(0, 100, 0, 50, 1, 14, 0);
    P.tornStrip(0, 100, 0, 50, 1, NaN, NaN);
    P.canopyPatter(g, 0, 0, 100, 100, 200, 0.2, { dur: 0 });
    P.canopyPatter(g, 0, 0, 100, 100, 200, NaN);
    P.canopyPatter(g, NaN, NaN, NaN, NaN, NaN, 0.5, { clipBotY: NaN });
    P.kerbAndGutter(g, 0, -400, 400, 100, 0);
    P.kerbAndGutter(g, NaN, 400, 400, NaN, NaN);
    P.boat(g, 500, 800, { s: NaN, sink: NaN, wet: NaN, waterlineY: NaN, t: NaN });
    P.boots(g, 500, 900, NaN, { mode: 'walk', phase: NaN });
    P.boots(g, 500, 900, 0, { mode: 'stamp', actionT: NaN });
    P.umbrella(g, 500, 800, { s: NaN, shieldAmt: NaN, closeAmt: NaN, tilt: NaN, t: NaN });
    P.hand(g, NaN, NaN, { rot: NaN, open: NaN, s: NaN });
    P.counter(g, { alpha: NaN, x: NaN, y: NaN, gap: NaN, sunk: [NaN, undefined, Infinity] });
    P.gull(g, NaN, NaN, NaN, { s: NaN, wingPhase: NaN, alpha: NaN });
    P.mixHex('#fff', '#000', NaN);
    P.rain(g, 0, { rect: [], len: [], w: [], speed: NaN });
    P.rainRings(g, 0, 100, 100, 50, 0, { rMax: -10 });
    P.splash(g, 500, 800, 0.1, { shield: true, shieldOffset: [] });
    P.splash(g, 500, 800, 0.1, { shield: true, shieldOffset: [NaN, 5] });
    P.boat(g, 500, 800, null);
    P.boat(g, 500, 800, { kind: 'news', s: -1, sink: 0.5, wet: 0.4, waterlineY: 600 });
    P.boat(g, 500, 800, { kind: 'news', sink: 1, wet: 1, shadow: { c: Infinity, dx: NaN } });
    P.gull(g, 100, 100, 0, { col: Infinity, colHi: NaN, s: -1 });
    P.mixHex('#zz', '#fff', 0);
    P.mixHex('#fff', '#zz', 0);
    P.jitter(null, 1, 2, 18);
    P.polyPath(g, null);
    P.sky(g, 0, null);
    P.sheet(g, null, Infinity, { shadow: { c: Infinity } });
  };
  record(P, draw);
});

test('mixHex reads 3, 6 and 8 digit hex and falls back to black', () => {
  const P = load();
  for (const c of ['#f80', '#ff8800', '#ff8800ff']) assert.strictEqual(P.mixHex(c, '#000', 0), 'rgb(255,136,0)', String(c));
  assert.strictEqual(P.mixHex('#zz', '#fff', 0), 'rgb(0,0,0)');
});

test('a negative-scale boat clips to the same side of the waterline as a positive one', () => {
  const P = load();
  const clipRect = s => { const calls = [], g = makeCtx(calls); P.boat(g, 500, 800, { s, waterlineY: 820 }); return calls.find(c => c[0] === 'rect'); };
  const pos = clipRect(1), neg = clipRect(-1);
  assert.deepStrictEqual(neg, pos);
  assert.ok(pos[2] < 820 && pos[2] + pos[4] === 820, 'clip covers up to the waterline');
});

test('malformed outline points and clip details are skipped instead of throwing', () => {
  const P = load(), calls = [], g = makeCtx(calls);
  assert.doesNotThrow(() => {
    P.jitter([[0, 0], [10, 0], null], 1, 2, 18);
    P.polyPath(g, [[0, 0], null, [10, 0]]);
    P.sheet(g, [[0, 0], null, [10, 0]], '#ffffff', { clipFn: 42 });
  });
  assert.ok(calls.some(c => c[0] === 'moveTo' && c[1] === 0 && c[2] === 0));
});

test('a bad outline point is dropped, not the edges around it, with or without jitter', () => {
  const P = load(), ok = [[0, 0], [100, 0], [100, 60]];
  for (const amp of [2, 0]) assert.deepStrictEqual(P.jitter([...ok, null], 1, amp, 18), P.jitter(ok, 1, amp, 18));
});

test('a sheet with no outline paints nothing, so it cannot refill the previous path', () => {
  const calls = [], P = load(), g = makeCtx(calls);
  for (const pts of [[], null]) P.sheet(g, pts, '#fff', { clipFn: () => calls.push(['clipFn']) });
  assert.deepStrictEqual(calls, []);
});

test('tornStrip samples its top edge all the way to x1', () => {
  const P = load(), pts = P.tornStrip(0, 100, 10, 50, 1, 0, 40);
  assert.deepStrictEqual(pts.slice(-3), [[100, 10], [100, 50], [0, 50]]);
});

test('an empty jittered sheet starts a path before it fills or clips', () => {
  const calls = [], P = load(), g = makeCtx(calls);
  P.sheet(g, [[0, 0], [0, 0]], '#ffffff');
  const first = calls.findIndex(c => c[0] === 'fill' || c[0] === 'clip');
  assert.ok(first > 0 && calls.slice(0, first).some(c => c[0] === 'beginPath'), 'no beginPath before ' + calls[first][0]);
});

test('a collapsed jittered sheet draws no fibre rect or clip', () => {
  const calls = [], P = load(), g = makeCtx(calls);
  P.sheet(g, [[0, 0], [0, 0]], '#ffffff');
  assert.ok(!calls.some(c => c[0] === 'fillRect' || c[0] === 'clip'), 'no fibre rect or clip on a collapsed path');
});
