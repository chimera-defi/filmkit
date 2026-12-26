const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const FK = require('../filmkit/canvas/core.js');

function draw(scene, time, overrides, canvas = {}) {
  const window = {};
  const load = path => vm.runInNewContext(
    fs.readFileSync(require.resolve('../examples/abc_series/' + path), 'utf8'), {window, FK});
  load('lib/kit.js');
  load('scenes/' + scene + '.js');
  const noop = () => {};
  const g = {save: noop, restore: noop, translate: noop, rotate: noop, scale: noop,
    beginPath: noop, roundRect: noop, fill: noop, clip: noop, fillRect: noop, ...canvas};
  window.SCENES[scene](g, time, {...window.KIT, note: noop, txt: noop, arrow: noop,
    line: noop, rect: noop, tag: noop, ...overrides});
}

test('e07 grows the primes tag from zero through the full entrance', () => {
  for (const t of [3.45, 3.455, 3.5, 3.65, 3.85]) {
    let scale = 0;
    draw('e07', t, {tag: (...args) => { scale = args.at(-1).sc; }});
    assert.equal(scale, t === 3.45 ? 0 : FK.prog(t, 3.45, 3.85, 'outBack'));
  }
});

test("e07 tag reaches 11px on a phone at the 33s audit frame", () => {
  let size = 0;
  draw("e07", 3.5, {tag: (...args) => { size = args.at(-2) * args.at(-1).sc; }});
  assert.ok(size * 390 / 1080 >= 11);
});

test('t09 sweeps the track width at constant opacity', () => {
  for (const t of [1.35, 2.4]) {
    const track = [];
    draw('t09', t, {}, {
      globalAlpha: 1,
      createLinearGradient: () => ({addColorStop() {}}),
      fillRect(x, y, w, h) {
        if (h === 210) track.push([w, this.globalAlpha]);
      }
    });
    assert.deepEqual(track, [[940 * FK.prog(t, .55, 2.15, 'inOut3'), .28 * .55]]);
  }
});

test('e13 crosses only the six repeated factors at full strength', () => {
  const crosses = [], stack = [];
  draw('e13', 3.4, {
    hl() {},
    cross(g, x, y, radius, width, color, progress) {
      if (progress) crosses.push([x + g.x, y + g.y, g.globalAlpha]);
    }
  }, {
    x: 0, y: 0, globalAlpha: 1,
    save() { stack.push([this.x, this.y, this.globalAlpha]); },
    restore() { [this.x, this.y, this.globalAlpha] = stack.pop(); },
    translate(x, y) { this.x += x; this.y += y; }
  });
  assert.deepEqual(crosses, [235, 435].flatMap(y => [480, 620, 760].map(x => [x, y, 1])));
});
