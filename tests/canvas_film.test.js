// node --test: filmkit/helpers/rail.js (pure, no browser)
const test = require('node:test'), assert = require('node:assert');
const rail = require('../filmkit/helpers/rail.js');
const near = (a, b, e = 1e-9) => assert.ok(Math.abs(a - b) < e, `${a} !~ ${b}`);
const R = rail([[0, 0], [30, 40], [90, 40], [90, 80]]); // 50 + 60 + 40 = 150 long

test('arc length, endpoints and clamping', () => {
  near(R.len, 150);
  const a = R.at(0), b = R.at(150);
  near(a[0], 0); near(a[1], 0); near(b[0], 90); near(b[1], 80);
  near(R.at(-5)[0], 0); near(R.at(999)[1], 80);                      // clamped, never extrapolated
  near(R.at(25)[0], 15); near(R.at(25)[1], 20); near(R.at(80)[2], 0); // mid first segment; tangent on the flat part
});

test('place: both ends of the body sit on the rail (chord midpoint and angle)', () => {
  for (const [d, half] of [[60, 10], [75, 20], [100, 12], [10, 10]]) { // straight, two corners, at the start
    const p = R.at(d - half), q = R.at(d + half), m = R.place(d, half), c = Math.hypot(q[0] - p[0], q[1] - p[1]) / 2;
    const ends = [-1, 1].map(s => [m.x + s * c * Math.cos(m.a), m.y + s * c * Math.sin(m.a)]);
    [p, q].forEach((e, i) => { near(ends[i][0], e[0]); near(ends[i][1], e[1]); });
  }
  near(R.place(75, 10).a, 0); near(R.place(75, 10).y, 40);               // on the flat run it lies along the rail
  near(Math.hypot(...[1, 2].map(i => R.at(70)[i - 1] - R.at(50)[i - 1])), 20, 1e-9); // arc 20 on a straight = chord 20
});

test('infinite distances and coordinates clamp to the rail ends', () => {
  near(R.at(Infinity)[0], 90); near(R.at(Infinity)[1], 80); near(R.at(-Infinity)[0], 0);
  near(R.dAt(Infinity), R.len); near(R.dAt(-Infinity), 0);
  near(R.yAt(Infinity), R.pts[R.pts.length - 1][1]); near(R.yAt(-Infinity), 0);
  near(R.place(Infinity, 0).x, 90); near(R.place(-Infinity, 0).x, 0);
  const M = rail([[-10, 0], [10, 20]]);
  near(M.dAt(Infinity), M.len); near(M.yAt(Infinity), 20);
});

test('dAt and yAt round trip on an x-monotone rail', () => {
  const M = rail([[0, 100], [200, 120], [500, 180], [800, 150]]);
  for (const x of [0, 50, 200, 333, 640, 800]) {
    const [px, py] = M.at(M.dAt(x));
    near(px, x, 1e-6); near(py, M.yAt(x), 1e-6);
  }
  near(M.dAt(0), 0); near(M.dAt(800), M.len, 1e-9); near(M.yAt(200), 120);
});

test('dAt and yAt clamp out-of-range x on rails with a vertical end segment', () => {
  const D = rail([[10, 0], [10, 10], [0, 0]]); // decreasing x, vertical start
  near(D.dAt(20), 0); near(D.yAt(20), 0);
  near(D.dAt(-5), D.len); near(D.yAt(-5), 0);
  const E = rail([[10, 0], [0, 0], [0, 10]]); // decreasing x, vertical end
  near(E.dAt(-5), E.len); near(E.yAt(-5), 10);
  near(E.dAt(20), 0); near(E.yAt(20), 0);
  const U = rail([[0, 0], [0, 10], [10, 0]]); // increasing x, vertical start
  near(U.dAt(-5), 0); near(U.yAt(-5), 0);
  near(U.dAt(20), U.len); near(U.yAt(20), 0);
});
