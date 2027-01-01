// node --test: the vox-map pack draws frame 0 and later frames against a recording ctx stub (no browser)
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js'), D = 'filmkit/styles/vox_map/';
const files = { '/filmkit/styles/vox_map/tokens.json': D + 'tokens.json', '/story_resolved.json': 'tests/fixtures/vox_story_resolved.json' };
global.XMLHttpRequest = function () {
  this.open = (m, u) => { this.u = u; }; this.send = () => { const f = files[this.u]; this.status = f ? 200 : 404; this.responseText = f ? fs.readFileSync(f, 'utf8') : ''; };
};
let calls = 0;
const g = new Proxy({}, { get: (_, k) => (k === 'measureText' ? () => ({ width: 40 }) : k === 'getImageData' ? (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) })
  : k.startsWith('create') ? () => g : () => { calls++; return g; }), set: () => true });
Object.assign(FK, { W: 1920, H: 1080, wait: [], A: {}, mk: (w, h) => ({ width: w, height: h, getContext: () => g }), shot(d) { FK.shots = { ...FK.shots, [d.id]: d }; } });
global.window = { FK };
for (const n of ['map', 'ink', 'collage', 'vox']) new Function(fs.readFileSync(D + n + '.js', 'utf8'))();

test('FK.vox registers the shot; frame 0, a zoom-in frame and the last frame draw without throwing', () => {
  const v = FK.vox(), S = JSON.parse(fs.readFileSync(files['/story_resolved.json'], 'utf8'));
  assert.ok(FK.shots.vox);
  for (const f of [0, 30, 100, 150, 175, 215, 238]) { calls = 0; FK.shots.vox.draw(g, f / S.fps); assert.ok(calls > 50, 'frame ' + f); }
});
test('camera: smoothstep between keys, zoom in log space, holds at the end', () => {
  const v = FK.vox();
  assert.ok(Math.abs(v.camAt(0).z - 0.6) < 1e-9); assert.ok(Math.abs(v.camAt(300).z - 0.4) < 1e-9);
  const mid = v.camAt(56 + 11).z; assert.ok(Math.abs(mid - Math.sqrt(0.6 * 0.32)) < 1e-9);
});
test('fixture: frames numeric, every element has a start', () => {
  const S = JSON.parse(fs.readFileSync(files['/story_resolved.json'], 'utf8'));
  for (const e of S.elements) assert.strictEqual(typeof e.at, 'number', e.type);
  for (const k of S.camera) assert.strictEqual(typeof k.at, 'number');
});

// extras: opt-in only. A logging ctx records every call; the story below adds each extra to the fixture.
const os = require('os'), path = require('path'), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'vox-'));
const base = JSON.parse(fs.readFileSync(files['/story_resolved.json'], 'utf8'));
const ext = { ...base, beats: [0, 60, 120], captions: true, label: 'LBL', label_size: 33, cross_scale: 2.4, credit_at: [1850, 58], credit: 'CRED', endcard: { lines: ['CARDA', 'CARDB'], frames: 60 },
  elements: [...base.elements, { type: 'sheet', line: 'L', word: 'W', at: 30, end: 100 }, { type: 'blob', lon: -6, lat: 38, at: 0, end: 240 }, { type: 'label', text: 'LATE', lon: -6, lat: 38, at: 10, end: 240 },
    { type: 'x', lon: -6, lat: 38, at: 10, end: 240 }, { type: 'piece', kind: 'slab', lon: -6, lat: 38, at: 0, end: 240, flip: true },
    { type: 'arrow', pts: [[-6, 38], [-30, 20]], at: 0, end: 240, mover: 'slab', dashed: 'nohead' }] };
fs.writeFileSync(path.join(tmp, 's.json'), JSON.stringify(ext));
fs.writeFileSync(path.join(tmp, 't.json'), JSON.stringify({ voice_start_frame: 4, words: [{ w: 'Hello', beat: 0, i: 0, t0: 0.1, t1: 0.4 }, { w: 'world', beat: 0, i: 1, t0: 0.5, t1: 0.9 }] }));
const rec = () => { const log = []; const q = new Proxy({}, { get: (_, k) => (k === 'measureText' ? () => ({ width: 40 }) : k === 'getImageData' ? (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) })
  : k.startsWith('create') ? () => q : (...a) => { log.push([k, a]); return q; }), set: () => true }); return { q, log }; };
const run = (opts, frame) => {
  Object.assign(files, { '/story_resolved.json': path.join(tmp, 's.json'), '/timing.json': path.join(tmp, 't.json') });
  const V = FK.vox_, seen = { el: [], fx: 0, slab: 0 };
  V.elements.blob = (g, e, f, c) => seen.el.push([e.type, f, typeof c.s, typeof c.z]);
  V.pieceFx = (g, e, f, draw) => { seen.fx++; draw(); };
  V.pieces.slab = [40, 40, 20, 20, g => { seen.slab++; }];
  FK.vox(opts); const { q, log } = rec(); FK.shots.vox.draw(q, frame / 30);
  files['/story_resolved.json'] = 'tests/fixtures/vox_story_resolved.json'; delete V.pieceFx; delete V.elements.blob; delete V.pieces.slab;
  return { seen, log, text: log.filter(l => l[0] === 'fillText').map(l => l[1][0]), scales: log.filter(l => l[0] === 'scale').map(l => l[1].join(',')) };
};
const drawStory = (story, frame, opts) => {
  const f = path.join(tmp, 'story-' + (drawStory.n = (drawStory.n || 0) + 1) + '.json');
  fs.writeFileSync(f, JSON.stringify(story)); files['/story_resolved.json'] = f;
  const { q, log } = rec();
  try { FK.vox(opts); FK.shots.vox.draw(q, frame / 30); }
  finally { files['/story_resolved.json'] = 'tests/fixtures/vox_story_resolved.json'; }
  return log;
};
const tokens = JSON.parse(fs.readFileSync(D + 'tokens.json', 'utf8'));
test('zero-length arrow and trail paths do not throw; spline keeps empty and single-point paths', () => {
  const ink = FK.vox_.ink(tokens, 1920, 1080);
  assert.deepStrictEqual(ink.spline([]), []); assert.deepStrictEqual(ink.spline([[1, 2]]), [[1, 2]]);
  for (const pts of [[], [[-6, 38]]]) {
    const story = { ...base, elements: [{ type: 'arrow', pts, at: 0, end: 100, mover: 'ship' }, { type: 'trail', pts, at: 0, end: 100 }] };
    assert.doesNotThrow(() => drawStory(story, 60));
  }
});
test('malformed arrow and trail points are skipped, not a crash', () => {
  for (const pts of [[[0, 0], null, [10, 10]], [null], 'oops', { 0: [0, 0] }]) {
    const story = { ...base, elements: [{ type: 'arrow', pts, at: 0, end: 100, mover: 'ship' }, { type: 'trail', pts, at: 0, end: 100 }] };
    assert.doesNotThrow(() => drawStory(story, 60));
  }
});
test('malformed non-array point entries are skipped, not a crash', () => {
  const story = { ...base, elements: [{ type: 'arrow', pts: [[0, 0], { 0: 1, 1: 2 }, [10, 10]], at: 0, end: 100, mover: 'ship' }] };
  assert.doesNotThrow(() => drawStory(story, 60));
});
test('arrowhead follows the incoming stroke when the path ends in a repeated point', () => {
  const ink = FK.vox_.ink(tokens, 1920, 1080), { q, log } = rec();
  ink.arrow(q, [[0, 96], [0, 100], [0, 100], [0, 100], [0, 100], [0, 100], [0, 100], [0, 100], [0, 100]], 1, 0);
  const ys = log.filter(l => l[0] === 'arc').map(l => l[1][1]);
  assert.ok(Math.min(...ys) < 85, 'arrowhead points back along the stroke: ' + Math.min(...ys));
});
test('extras do not need beats when captions and credit are off', () => {
  const story = { ...base, elements: [], label: 'L', endcard: { lines: ['CARD'], frames: 60 } };
  const text = drawStory(story, 220, { extras: true }).filter(l => l[0] === 'fillText').map(l => l[1][0]);
  assert.ok(text.includes('L')); assert.ok(text.includes('CARD'));
});
test('a reveal of an empty region sends no NaN to canvas', () => {
  const story = { ...base, map: { ...base.map, land: [...base.map.land, { name: 'Empty', featured: true, pts: [] }] }, elements: [{ type: 'reveal', region: 'Empty', at: 0 }] };
  const bad = drawStory(story, 30).flatMap(([k, a]) => a.filter(v => typeof v === 'number' && !Number.isFinite(v)).map(() => [k, a]));
  assert.deepStrictEqual(bad, []);
});
test('an empty border is skipped, not a crash', () => {
  const story = { ...base, map: { ...base.map, borders: [[]] } };
  assert.doesNotThrow(() => drawStory(story, 30));
});
test('a reveal fills every ring of a multi-ring region', () => {
  let starts = [];
  const ctx = { beginPath() { starts = []; }, moveTo(x, y) { starts.push([x, y]); }, lineTo() {}, closePath() {}, fill() {},
    stroke() {}, rect() {}, save() {}, restore() {}, translate() {}, scale() {}, clip() {}, setLineDash() {}, arc() {},
    drawImage() {}, fillRect() {}, rotate() {}, fillText() {}, measureText: () => ({ width: 10 }) };
  const story = { map: { bounds: [0, 0, 10, 10], width: 100, land: [
    { name: 'France', ne: true, featured: true, region: true, pts: [[1, 1], [2, 1], [2, 2], [1, 2]] },
    { name: 'France#0.1', ne: true, featured: true, region: true, pts: [[5, 5], [6, 5], [6, 6], [5, 6]] }] } };
  const M = FK.vox_.map(story, tokens, 100, 100);
  M.sweep(ctx, M.cam({ lon: 5, lat: 5, z: 1 }), 'France', 1);
  assert.strictEqual(starts.length, 2, 'both rings in the reveal fill');
});
test('a land polygon cut at the map edge still fills to the edge', () => {
  let path = [], fills = [];
  const ctx = { beginPath() { path = []; }, moveTo(x, y) { path.push([x, y]); }, lineTo(x, y) { path.push([x, y]); },
    closePath() {}, fill() { fills.push(path.slice()); }, stroke() {}, rect() {}, save() {}, restore() {}, clip() {},
    translate() {}, rotate() {}, scale() {}, drawImage() {}, fillRect() {}, arc() {}, setLineDash() {}, fillText() {},
    measureText: () => ({ width: 10 }) };
  const story = { map: { bounds: [-180, -90, 180, 90], width: 360, land: [{ name: 'Ice', ne: true, featured: false,
    cut: [1, 2, 3], pts: [[0, -70], [180, -80], [180, -90], [-180, -90], [-180, -80]] }] } };
  const oldMk = FK.mk; FK.mk = (w, h) => ({ width: w, height: h, getContext: () => ctx });
  try {
    const M = FK.vox_.map(story, tokens, 1920, 1080);
    M.draw(ctx, M.cam({ lon: 0, lat: 0, z: 0.5 }));
    assert.ok(Math.max(...fills[0].map(p => p[1])) > 175, 'land fill reaches the south edge: ' + Math.max(...fills[0].map(p => p[1])));
  } finally { FK.mk = oldMk; }
});
test('the compass rose stays solid after a dashed border', () => {
  let dash = [], arc = false, dashedRose = false;
  const ctx = { beginPath() {}, moveTo() {}, lineTo() {}, closePath() {}, fill() {}, stroke() { if (arc && dash.length) dashedRose = true; arc = false; },
    rect() {}, save() {}, restore() {}, clip() {}, translate() {}, rotate() {}, scale() {}, drawImage() {}, fillRect() {},
    arc() { arc = true; }, setLineDash(d) { dash = d; }, fillText() {}, measureText: () => ({ width: 10 }) };
  const story = { map: { bounds: [-75, 5, 25, 62], width: 7200, land: [], borders: [[[-10, 20], [10, 30]]], compass: [-45, 14] } };
  const oldMk = FK.mk; FK.mk = (w, h) => ({ width: w, height: h, getContext: () => ctx });
  try {
    const M = FK.vox_.map(story, tokens, 1920, 1080);
    M.draw(ctx, M.cam({ lon: -45, lat: 14, z: 0.5 }));
  } finally { FK.mk = oldMk; }
  assert.ok(!dashedRose, 'compass arcs stroked with the border dash');
});
test('both arms of a figure use the same robe fill', () => {
  const C = FK.vox_.collage(tokens, 1920, 1080), fills = []; let fs;
  const q = new Proxy({}, { get: (o, k) => (k === 'measureText' ? () => ({ width: 40 }) : k === 'getImageData' ? (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) })
    : k.startsWith('create') ? () => q : (...a) => { if (k === 'roundRect') fills.push(fs); return q; }), set: (o, k, v) => { if (k === 'fillStyle') fs = v; o[k] = v; return true; } });
  const mk = FK.mk; FK.mk = (w, h) => ({ width: w, height: h, getContext: () => q });
  try { C.piece(q, 'sailor', false, 100, 100, 100, 1, 0); } finally { FK.mk = mk; }
  assert.strictEqual(fills.length, 2); assert.strictEqual(fills[0], fills[1]);
});
test('a registered piece uses the same wobbly scissor edge as the pack pieces', () => {
  const C = FK.vox_.collage(tokens, 1920, 1080), sets = [];
  const ctx = () => { const calls = []; const q = new Proxy({}, { get: (o, k) => (k === 'measureText' ? () => ({ width: 40 }) : k === 'getImageData' ? (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) })
    : k.startsWith('create') ? () => q : (...a) => { if (k === 'drawImage') calls.push(a); return q; }), set: (o, k, v) => { o[k] = v; return true; } }); return { q, calls }; };
  const mk = FK.mk; FK.mk = (w, h) => { const { q, calls } = ctx(); sets.push(calls); return { width: w, height: h, getContext: () => q }; };
  try {
    FK.vox_.pieces.slab = [40, 40, 20, 20, g => { g.fillStyle = 'rgb(0,0,0)'; g.fillRect(0, 0, 40, 40); }];
    C.piece(ctx().q, 'slab', false, 100, 100, 100, 1, 0);
  } finally { FK.mk = mk; delete FK.vox_.pieces.slab; }
  const edge = sets.find(s => s.length === 40);
  assert.ok(edge, 'scissor edge copies drawn');
  const rs = edge.map(([, x, y]) => Math.hypot(x - 30, y - 30));
  assert.ok(Math.max(...rs) - Math.min(...rs) > 1, 'edge radius wobbles');
});
test('ransom measures and centres by code point, not UTF-16 unit', () => {
  const C = FK.vox_.collage(tokens, 1920, 1080), { q } = rec(), w = 96 * 0.9 + 9;
  const r = C.ransom(q, '\u{1F600}A', 100, 200, 100, 1, 0, 96);
  assert.ok(Math.abs((r.x1 - r.x0) - 2 * w) < 1e-9, 'two glyphs wide'); assert.ok(Math.abs((r.x0 + r.x1) / 2 - 100) < 1e-9, 'centred');
});
test('title types by code point, not UTF-16 unit', () => {
  const C = FK.vox_.collage(tokens, 1920, 1080), { q, log } = rec();
  for (const [k, want] of [[0, '\u{1F600}'], [1, '\u{1F600}A'], [2, '\u{1F600}AB']]) {
    log.length = 0; C.title(q, { lines: ['\u{1F600}AB'], fig: 1 }, k, 0);
    assert.strictEqual(log.find(l => l[0] === 'fillText')[1][0], want, 'frame ' + k);
  }
});
test('credit types by code point, not UTF-16 unit', () => {
  const shown = f => drawStory({ ...base, beats: [0], frames: 240, elements: [], credit: '\u{1F600}AB' }, f, { extras: true })
    .filter(l => l[0] === 'fillText').map(l => l[1][0]).find(s => s && s.length);
  assert.strictEqual(shown(54), '\u{1F600}'); assert.strictEqual(shown(56), '\u{1F600}AB');
  for (let f = 54; f < 62; f++) for (const ch of shown(f)) assert.ok(ch.codePointAt(0) < 0xD800 || ch.codePointAt(0) > 0xDFFF, 'lone surrogate at frame ' + f);
});
test('a long sheet line and word shrink to stay on the sheet', () => {
  const C = FK.vox_.collage(tokens, 1920, 1080), fonts = [];
  const q = new Proxy({}, { get: (o, k) => (k === 'measureText' ? () => ({ width: 2040 }) : k === 'font' ? o.font : () => q), set: (o, k, v) => { if (k === 'font') fonts.push(v); o[k] = v; return true; } });
  const r = C.sheet(q, { line: 'L', word: 'A'.repeat(18) }, 200, 0);
  assert.ok(r.x0 >= 960 - 530 && r.x1 <= 960 + 530, `word ${r.x0}..${r.x1}`); assert.ok(fonts.some(x => x.startsWith('bold 26px')), 'line at half size');
});
test('paper text with missing or non-string fields is skipped, not a crash', () => {
  const els = ['ransom', 'tag', 'title', 'sheet'].map(type => ({ type, lon: -6, lat: 38, at: 0, end: 100 }));
  els.push({ type: 'ransom', text: ['x'], lon: -6, lat: 38, at: 0, end: 100 }, { type: 'title', lines: 'oops', at: 0, end: 100 }, { type: 'sheet', line: 5, word: ['x'], at: 0, end: 100 });
  assert.doesNotThrow(() => drawStory({ ...base, elements: els }, 30));
});
test('a note with missing or non-string text is skipped, not a crash', () => {
  const ink = FK.vox_.ink(tokens, 1920, 1080), { q } = rec();
  for (const text of [undefined, null, 123, ['x']]) assert.doesNotThrow(() => ink.note(q, text, 10, 20, 40, 5, 0));
  assert.doesNotThrow(() => drawStory({ ...base, elements: [{ type: 'note', at: 0, end: 100 }] }, 30));
});
test('note types by code point, not UTF-16 unit', () => {
  const ink = FK.vox_.ink(tokens, 1920, 1080), { q, log } = rec();
  for (const [k, want] of [[0, '\u{1F600}'], [1, '\u{1F600}A'], [2, '\u{1F600}AB']]) {
    log.length = 0; ink.note(q, '\u{1F600}AB', 10, 20, 40, k, 0);
    assert.strictEqual(log.find(l => l[0] === 'fillText')[1][0], want, 'frame ' + k);
  }
});
test('extras on: element hook, pieceFx, registered mover, flip, label, cross, captions, standing label', () => {
  const r = run({ extras: true }, 20);
  assert.deepStrictEqual(r.seen.el[0], ['blob', 20, 'function', 'number']); assert.ok(r.seen.fx >= 2, 'pieceFx for the piece and the mover'); assert.ok(r.seen.slab >= 1, 'registered kind drawn');
  for (const t of ['LATE', 'LBL', 'Hello world']) assert.ok(r.text.includes(t), t);
  assert.ok(r.scales.includes('-1,1'), 'flip'); assert.ok(r.scales.includes('2.4,2.4'), 'cross scale');
});
test('extras on: end card and credit come after the frame', () => {
  const r = run({ extras: true }, 220);
  for (const t of ['CARDA', 'CARDB']) assert.ok(r.text.includes(t), t); assert.ok(r.text.some(x => x && 'CRED'.startsWith(x)), 'credit typed');
});
test('extras on: a tall end card scales down and re-centres to stay inside the frame', () => {
  const lines = Array.from({ length: 12 }, (_, i) => 'LINE' + i);
  const log = drawStory({ ...base, beats: [0], frames: 240, elements: [], endcard: { lines, frames: 60 } }, 239, { extras: true });
  const ri = log.map(l => l[0]).lastIndexOf('fillRect'), before = log.slice(0, ri);
  const ty = before.filter(l => l[0] === 'translate').pop()[1][1], sc = before.filter(l => l[0] === 'scale').pop()[1][0], [, ry, , rh] = log[ri][1];
  assert.ok(ty + sc * ry >= 0 && ty + sc * (ry + rh) <= 1080, `card ${ty + sc * ry}..${ty + sc * (ry + rh)}`);
});
test('bare FK.vox() ignores every extra', () => {
  const r = run(undefined, 20);
  assert.strictEqual(r.seen.el.length, 0); assert.strictEqual(r.seen.fx, 0); assert.ok(!r.text.includes('LBL') && !r.text.includes('LATE'));
  assert.ok(!r.scales.includes('-1,1') && !r.scales.includes('2.4,2.4')); assert.ok(r.seen.slab >= 1, 'a registered kind still draws (it was asked for by name)');
});
test('extras scale with the frame: a caption over a sheet stays inside 1280x720, label and credit do not overlap', () => {
  Object.assign(FK, { W: 1280, H: 720 });
  try {
    const r = run({ extras: true }, 40), ys = r.log.filter(l => l[0] === 'translate').map(l => l[1][1]);
    const cap = r.log.findIndex(l => l[0] === 'fillText' && l[1][0] === 'Hello world'), t = r.log.slice(0, cap).filter(l => l[0] === 'translate').pop();
    assert.ok(t[1][1] > 720 * 0.3 && t[1][1] < 720 - 20, 'caption y ' + t[1][1]);
    const q = run({ extras: true }, 220), tr = q.log.filter(l => l[0] === 'translate').map(l => l[1]), card = tr.find(a => Math.abs(a[0] - 640) < 1 && Math.abs(a[1] - 436 * 2 / 3) < 1);
    assert.ok(card, 'end card centred at 436 * 720/1080');
    const boxes = []; q.log.forEach((l, i) => { if (l[0] === 'fillRect' && l[1][3] < 100 && q.log[i - 2] && q.log[i - 2][0] === 'translate') { const [x, y] = q.log[i - 2][1]; boxes.push({ y0: y + l[1][1], y1: y + l[1][1] + l[1][3], x0: x + l[1][0], x1: x + l[1][0] + l[1][2] }); } });
    const [lab, cred] = boxes.slice(-2); assert.ok(lab && cred && (cred.y0 >= lab.y1 - 1 || cred.x0 >= lab.x1 || cred.x1 <= lab.x0), 'credit clear of label');
  } finally { Object.assign(FK, { W: 1920, H: 1080 }); }
});
test('a long caption wraps onto two strips split between words', () => {
  const words = Array.from({ length: 24 }, (_, i) => ({ w: 'word' + 'x'.repeat(i % 5), beat: 0, i, t0: i * 0.05, t1: i * 0.05 + 0.04 }));
  const tf = path.join(tmp, 'long-timing.json'), sf = path.join(tmp, 'long-story.json');
  fs.writeFileSync(tf, JSON.stringify({ voice_start_frame: 0, words }));
  fs.writeFileSync(sf, JSON.stringify({ ...base, beats: [0], frames: 240, captions: true, elements: [] }));
  const log = [], q = new Proxy({}, { get: (_, k) => (k === 'measureText' ? s => ({ width: [...String(s)].length * 24 })
    : k === 'getImageData' ? (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) })
    : k.startsWith('create') ? () => q : (...a) => { log.push([k, a]); return q; }), set: () => true });
  const oldS = files['/story_resolved.json'], oldT = files['/timing.json'];
  files['/story_resolved.json'] = sf; files['/timing.json'] = tf;
  try { FK.vox({ extras: true }); FK.shots.vox.draw(q, 60 / 30); }
  finally { files['/story_resolved.json'] = oldS; files['/timing.json'] = oldT; }
  const texts = log.filter(l => l[0] === 'fillText' && /^word/.test(l[1][0])).map(l => l[1][0]);
  assert.strictEqual(texts.length, 2, 'wrapped onto two strips');
  assert.strictEqual(texts.join(' '), words.map(w => w.w).join(' '), 'split between words, nothing lost');
});
test('malformed extras credit, label and endcard lines are skipped, not a crash', () => {
  for (const over of [{ credit: 123 }, { credit: {} }, { label: 123 }, { endcard: { lines: 'oops', frames: 60 } },
    { endcard: { lines: [1, null, 'OK'], frames: 60 } }, { endcard: {}, frames: 240 }]) {
    const story = { ...base, beats: [0], elements: [], ...over };
    assert.doesNotThrow(() => drawStory(story, 220, { extras: true }), JSON.stringify(over));
  }
  const text = drawStory({ ...base, beats: [0], elements: [], endcard: { lines: [1, null, 'OK'], frames: 60 } }, 220, { extras: true })
    .filter(l => l[0] === 'fillText').map(l => l[1][0]);
  assert.ok(text.includes('OK')); assert.ok(!text.includes('undefined'));
});
test('cleanup', () => fs.rmSync(tmp, { recursive: true, force: true }));
test('malformed stroke points and options are skipped, not a crash', () => {
  const ink = FK.vox_.ink(tokens, 1920, 1080), { q, log } = rec();
  assert.doesNotThrow(() => {
    ink.spline([[0, 0], null, [10, 10]]);
    ink.line(q, [[0, 0], null, [10, 10]], 1, 0);
    ink.line(q, null, 1, 0);
    ink.line(q, [[0, 0], [10, 10]], 1, 0, null);
    ink.line(q, [[0, 0], [10, 10]], 1, 0, { w: NaN, dash: 'bad' });
    ink.arrow(q, [[0, 0], null, [10, 10]], 1, 0);
  });
  assert.ok(log.some(l => l[0] === 'arc'));
  const bad = log.flatMap(([k, a]) => a.filter(v => typeof v === 'number' && !Number.isFinite(v)).map(() => [k, a]));
  assert.deepStrictEqual(bad, []);
});
test('prototype-named land and reveal regions do not collide with Object.prototype', () => {
  for (const name of ['__proto__', 'constructor', 'toString']) {
    const story = { map: { bounds: [0, 0, 10, 10], width: 100, land: [{ name, ne: true, featured: true, region: true, pts: [[1, 1], [2, 1], [2, 2], [1, 2]] }] } };
    const M = FK.vox_.map(story, tokens, 100, 100);
    assert.doesNotThrow(() => M.sweep(g, M.cam({ lon: 5, lat: 5, z: 1 }), name, 1));
    assert.strictEqual(M.region(name).name, name);
  }
});
test('highlight at the start of its reveal paints nothing', () => {
  const ink = FK.vox_.ink(tokens, 1920, 1080), { q, log } = rec();
  ink.highlight(q, 100, 300, 200, 0);
  assert.strictEqual(log.filter(l => l[0] === 'fill').length, 0);
  ink.highlight(q, 100, 300, 200, 1);
  assert.strictEqual(log.filter(l => l[0] === 'fill').length, 1);
  assert.ok(log.filter(l => l[0] === 'lineTo').every(l => l[1].every(Number.isFinite)));
});
