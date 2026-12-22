// node --test: canvas fx state handling against a stateful ctx stub (no browser)
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');
const FK = require('../filmkit/canvas/core.js');
global.window = { FK };
new Function(fs.readFileSync('filmkit/canvas/fx.js', 'utf8'))();

const ctx = () => {
  const stack = [], g = { globalAlpha: 1, globalCompositeOperation: 'source-over', filter: 'none', fillStyle: '#000', lineWidth: 1 };
  g.save = () => stack.push([g.globalAlpha, g.globalCompositeOperation, g.filter, g.fillStyle, g.lineWidth]);
  g.restore = () => { const s = stack.pop(); if (s) [g.globalAlpha, g.globalCompositeOperation, g.filter, g.fillStyle, g.lineWidth] = s; };
  return g;
};

test('fx.blurred: the unblurred (px < 0.4) path restores the caller ctx state', () => {
  const g = ctx(); Object.assign(g, { globalAlpha: 0.7, globalCompositeOperation: 'screen', filter: 'blur(1px)', fillStyle: '#123456', lineWidth: 5 });
  let drawn = 0;
  FK.blurred(g, 0.2, c => { drawn++; c.globalAlpha = 0.2; c.globalCompositeOperation = 'multiply'; c.filter = 'blur(9px)'; c.fillStyle = '#fff'; c.lineWidth = 9; });
  assert.strictEqual(drawn, 1);
  assert.deepStrictEqual([g.globalAlpha, g.globalCompositeOperation, g.filter, g.fillStyle, g.lineWidth], [0.7, 'screen', 'blur(1px)', '#123456', 5]);
});
