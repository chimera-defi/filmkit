// filmkit rail: a polyline path in any coordinate space; things ride it by arc length so they cannot leave it.
// R = FK.rail([[x, y], ...]) -> {pts, len, at(d) -> [x, y, tangent angle], dAt(x), yAt(x) (x-monotone rails),
// place(d, half) -> {x, y, a}: a rigid body of length 2 * half whose two ends touch the rail}.
// A train that enters a tunnel: clip at the mouth with g.clip (inside g.save), never draw through the stone.
(() => {
  const rail = pts => {
    const fin = (v, d = 0) => (typeof v === 'number' && Number.isFinite(v) && Math.abs(v) <= 1e150 ? v : d);
    const qry = v => (typeof v === 'number' && Number.isFinite(v) ? v : 0);
    pts = Array.from(Array.isArray(pts) ? pts : [], p => (Array.isArray(p) ? [fin(p[0]), fin(p[1])] : [0, 0]));
    const c = [0], cl = (v, a, b) => Math.max(a, Math.min(b, Number.isFinite(v) ? v : (v > 0 ? b : a))), n = pts.length;
    for (let i = 1; i < n; i++) {
      c.push(c[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    }
    if (n < 2) {
      const p = pts[0] || [0, 0];
      return { pts, len: 0, at: () => [p[0], p[1], 0], dAt: () => 0, yAt: () => p[1],
        place: () => ({ x: p[0], y: p[1], a: 0 }) };
    }
    const len = c[n - 1], down = pts[n - 1][0] < pts[0][0];
    const seg = (v, key) => { // segment j and fraction f for arc length (key 0) or x (key 1)
      let j = 1; const val = i => (key ? pts[i][0] : c[i]);
      while (j < n - 1 && (key && down ? v < val(j) : v > val(j))) j++;
      const dv = val(j) - val(j - 1), dir = key && down ? -1 : 1;
      const f = dv ? (v - val(j - 1)) / dv : ((v - val(j)) * dir > 0 ? 1 : 0);
      return [j, cl(f, 0, 1)];
    };
    const at = d => {
      const [j, f] = seg(cl(qry(d), 0, len), 0), a = pts[j - 1], b = pts[j];
      let dx = b[0] - a[0], dy = b[1] - a[1];
      if (dx === 0 && dy === 0) { // repeated point: borrow the nearest real edge for the tangent
        let k = j; while (k < n && pts[k][0] === a[0] && pts[k][1] === a[1]) k++;
        if (k < n) { dx = pts[k][0] - a[0]; dy = pts[k][1] - a[1]; }
        else { k = j - 1; while (k > 0 && pts[k][0] === a[0] && pts[k][1] === a[1]) k--; dx = a[0] - pts[k][0]; dy = a[1] - pts[k][1]; }
      }
      return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, Math.atan2(dy, dx)];
    };
    const dAt = x => { const [j, f] = seg(qry(x), 1); return c[j - 1] + f * (c[j] - c[j - 1]); };
    const yAt = x => { const [j, f] = seg(qry(x), 1); return pts[j - 1][1] + (pts[j][1] - pts[j - 1][1]) * f; };
    const place = (d, half) => {
      d = qry(d); half = qry(half);
      const p = at(d - half), q = at(d + half),
        a = q[0] !== p[0] || q[1] !== p[1] ? Math.atan2(q[1] - p[1], q[0] - p[0]) : at(d)[2];
      return { x: (p[0] + q[0]) / 2, y: (p[1] + q[1]) / 2, a };
    };
    return { pts, len, at, dAt, yAt, place };
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = rail;
  if (typeof window !== 'undefined') window.FK = Object.assign(window.FK || {}, { rail });
})();
