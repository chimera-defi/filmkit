// node --test: the standard end card draws nothing before its window, then title, credit lines, repo and org, and no disclaimer
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
global.window = { FK: { ...require('../filmkit/canvas/core.js'), W: 1920, H: 1080, TL: { duration: 10 } } };
new Function(fs.readFileSync('filmkit/helpers/endcard.js', 'utf8'))();
const rec = () => { const t = [], g = { font: '', measureText(s) { return { width: s.length * parseFloat(this.font.match(/([\d.]+)px/)[1]) * 0.55 }; }, fillText: s => t.push(s), save() {}, restore() {}, fillRect() {} }; return { g, t }; };

test('nothing before the last o.seconds', () => { const { g, t } = rec(); window.FK.endcard(g, 5, { seconds: 4 }); assert.deepEqual(t, []); });
test('card: title, credit lines, repo and org; no disclaimer', () => {
  const { g, t } = rec(); window.FK.endcard(g, 9.5, { seconds: 4, lines: ['Film: Claude Sonnet 5.5', 'Art: GPT Image 2'] });
  assert.deepEqual(t, ['FilmKit', 'Film: Claude Sonnet 5.5', 'Art: GPT Image 2', 'Chimeric Labs', 'chimericlabs.xyz', 'github.com/chimera-defi/filmkit']);
  assert.ok(t.includes('chimericlabs.xyz'));   // every film's end card shows the site, by default
  assert.ok(!t.join(' ').toLowerCase().includes('affiliated'));
});
test('site line is a default and can be replaced', () => { const { g, t } = rec(); window.FK.endcard(g, 9.5, { seconds: 4, site: 'example.org' }); assert.ok(t.includes('example.org') && !t.includes('chimericlabs.xyz')); });
test('portrait wraps a long credit line in two', () => {
  window.FK.W = 1080; window.FK.H = 1920; const { g, t } = rec(); window.FK.endcard(g, 9.9, { seconds: 4, lines: ['Stickers, camera and sound: drawn and synthesised in code'] });
  assert.ok(t.length > 5); window.FK.W = 1920; window.FK.H = 1080;
});
test('a short film never gets a card longer than 40% of it', () => {
  window.FK.TL.duration = 2; let r = rec(); window.FK.endcard(r.g, 1.0, { seconds: 3.5 }); assert.deepEqual(r.t, []);
  r = rec(); window.FK.endcard(r.g, 1.9, { seconds: 3.5 }); assert.ok(r.t.length > 0); window.FK.TL.duration = 10;
});
test('malformed endcard fields are ignored and context is restored', () => {
  let restored = 0; const t = [];
  const g = { font: '', measureText: () => ({ width: 10 }), fillText: s => t.push(s), fillRect() {}, save() {}, restore() { restored++; } };
  window.FK.endcard(g, 9.9, { seconds: 'bad', title: 123, lines: [123, 'Valid line', {}], org: [], site: {}, repo: null });
  assert.deepEqual(t, ['FilmKit', 'Valid line', 'Chimeric Labs', 'chimericlabs.xyz', 'github.com/chimera-defi/filmkit']);
  assert.strictEqual(restored, 1);
});
test('a long credit list shrinks to stay inside the frame', () => {
  window.FK.W = 1080; window.FK.H = 1920; const ys = []; const r = rec(); r.g.fillText = (s, x, y) => ys.push(y);
  window.FK.endcard(r.g, 9.9, { seconds: 4, lines: Array(6).fill('Model credits for the stills, the clips, the music and the sound, one long line that has to wrap') });
  assert.ok(Math.max(...ys) < 1920 * 0.95); window.FK.W = 1920; window.FK.H = 1080;
});
test('a long credit list on a landscape frame shrinks to stay inside the frame', () => {
  const ys = []; const r = rec(); r.g.fillText = (s, x, y) => ys.push(y);
  window.FK.endcard(r.g, 9.9, { seconds: 4, lines: Array(10).fill('Model credits for the stills, the clips, the music and the sound, one long line that has to wrap') });
  assert.ok(Math.max(...ys) < 1080 * 0.92);
});

test('non-finite or non-positive frame sizes and timeline durations draw nothing', () => {
  const savedW = window.FK.W, savedH = window.FK.H, savedTL = window.FK.TL;
  try {
    for (const [W, H, D] of [[Infinity, 1080, 10], [1920, Infinity, 10], [0, 0, 10], [-10, -10, 10], [NaN, 1080, 10], [1920, 1080, '10'], [1920, 1080, true]]) {
      window.FK.W = W; window.FK.H = H; window.FK.TL = { duration: D };
      const { g, t } = rec(); window.FK.endcard(g, 9.5, { seconds: 4 });
      assert.deepEqual(t, [], `W=${W} H=${H} D=${String(D)}`);
    }
  } finally { window.FK.W = savedW; window.FK.H = savedH; window.FK.TL = savedTL; }
});
