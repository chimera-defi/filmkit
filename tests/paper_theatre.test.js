// node --test: paper-theatre draws the same canvas calls every run, in any scene order.
<<<<<<< ours
// BASELINE holds hashes captured from the unchanged style file; only the sheet clipFn alpha-leak fix
// (boats/insert/finish, via the newsprint clip) changed original scene hashes, and negDrips records
// the negative-time kerbDrips wrap fix.
=======
// The hashes below were captured from the unchanged style file; only the negative-time kerbDrips
// wrap fix deliberately changes a scene (negDrips), while every original scene keeps its hash.
>>>>>>> theirs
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
      return (...a) => { calls.push([k, ...a.map(v => (typeof v === 'object' && v ? '[obj]' : v))]); return g; };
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
  sky: '6ed6ed685b1ade60', town: '143539b8dc1e829c', street: '1908367aa486978f',
<<<<<<< ours
  weather: '5c6e660cd9f66724', boats: '771a4f0570c8ff16', child: '591681e95a587717',
  bike: '5ac9b13d63ff661b', splash: 'b55f1eb6af4bdac1', patter: 'bd3d42abefaea74a',
  hand: '62ee8487ebd733a7', insert: '503adf878a30145e', finish: '32eb9e62617832db',
  finale: '36e8d55a9261b648',
};
const EXPECTED = {
  ...BASELINE,
  boats: '38497e70569505e5', insert: '01f21d64de86cdc3', finish: 'e6348054033097f2',
  negDrips: '63715a07a5d245d1',
=======
  weather: '5c6e660cd9f66724', negDrips: '63715a07a5d245d1', boats: '771a4f0570c8ff16',
  child: '591681e95a587717', bike: '5ac9b13d63ff661b', splash: 'b55f1eb6af4bdac1',
  patter: 'bd3d42abefaea74a', hand: '62ee8487ebd733a7', insert: '503adf878a30145e',
  finish: '32eb9e62617832db', finale: '36e8d55a9261b648',
>>>>>>> theirs
};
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
  return { hash: crypto.createHash('sha256').update(JSON.stringify(calls)).digest('hex').slice(0, 16), calls };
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
<<<<<<< ours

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
    P.rainRings(g, 0, 100, 100, 50, 0, { period: 0 });
    P.bike(g, 1400, 1200, { r: 0, dist: 200 });
    P.splash(g, 500, 800, -0.18, { dur: 0 });
    P.canalWater(g, 0, 100, 0, 0, 0, { warm: true, sunX: 50 });
  };
  record(P, draw);
});
=======
>>>>>>> theirs
