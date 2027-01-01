// filmkit canvas core: pure maths and timeline lookups. No DOM; loads in Node (module.exports) and page (window.FK).
(() => {
  const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = {
    linear: t => t, in: t => t * t, out: t => 1 - (1 - t) * (1 - t),
    inOut: t => (t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t)),
    in3: t => t * t * t, out3: t => 1 - Math.pow(1 - t, 3),
    inOut3: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    outBack: t => 1 + 2.70158 * Math.pow(t - 1, 3) + 1.70158 * Math.pow(t - 1, 2),
    anticipate: t => t * t * (2.70158 * t - 1.70158), // dips backwards first, then goes
  };
  const fn = e => (typeof e === 'function' ? e : ease[e || 'linear'] || ease.linear);
  const mix = (a, b, t) => (typeof a === 'number' ? lerp(a, b, t)
    : Array.isArray(a) ? a.map((v, i) => mix(v, b[i], t))
      : Object.fromEntries(Object.keys(a).map(k => [k, mix(a[k], b[k], t)])));
  const prog = (t, t0, t1, e = 'linear') => fn(e)(clamp((t - t0) / (t1 - t0)));
  const lerpLog = (a, b, t) => a * Math.pow(b / a, t); // zoom-style: equal ratios per step
  const e = (name, t) => fn(name)(clamp(t));
  const onTwos = (t, fps = 12) => Math.floor(t * fps + 1e-6) / fps;
  function keys(track, t) { // [[time, value, easeOfSegmentStartingHere?], ...]; holds both ends
    if (t <= track[0][0]) return track[0][1];
    for (let i = 0; i < track.length - 1; i++) {
      const [t0, v0, e] = track[i], [t1, v1] = track[i + 1];
      if (t < t1) return mix(v0, v1, fn(e)((t - t0) / (t1 - t0)));
    }
    return track[track.length - 1][1];
  }
  const hash = (i, seed = 0) => {
    let h = (Math.imul(i | 0, 374761393) + Math.imul(seed | 0, 668265263)) | 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  };
  const rand = seed => { // mulberry32 stream
    let a = (seed * 2654435761) >>> 0 || 1;
    return () => {
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };
  function noise(x, y = 0, seed = 0) { // smooth value noise in [-1, 1]
    const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
    const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy), h = (a, b) => hash(a + Math.imul(b, 7919), seed);
    return lerp(lerp(h(xi, yi), h(xi + 1, yi), u), lerp(h(xi, yi + 1), h(xi + 1, yi + 1), u), v) * 2 - 1;
  }
  function spline(pts, t) { // Catmull-Rom through [[t, x, y], ...] -> [x, y]; clamps outside
    const n = pts.length;
    if (t <= pts[0][0]) return [pts[0][1], pts[0][2]];
    if (t >= pts[n - 1][0]) return [pts[n - 1][1], pts[n - 1][2]];
    let i = 0;
    while (i < n - 2 && t >= pts[i + 1][0]) i++;
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(n - 1, i + 2)];
    const u = (t - p1[0]) / (p2[0] - p1[0]);
    const cr = k => 0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * u + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u * u
      + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u * u * u);
    return [cr(1), cr(2)];
  }
  // Layer matrix [a,b,c,d,e,f] (canvas transform order). depth 1 = world plane, 0 = infinitely far.
  function camMatrix(c, depth, o = {}, W = 1920, H = 1080) {
    c = Object.assign({ x: W / 2, y: H / 2, zoom: 1, rot: 0, shake: 0, seed: 1, t: 0 }, c);
    const sx = noise(c.t * 11, 0, c.seed) * c.shake, sy = noise(c.t * 11, 7, c.seed + 1) * c.shake;
    const z = 1 + (c.zoom - 1) * depth, r = c.rot * depth + noise(c.t * 8, 3, c.seed + 2) * c.shake * 0.0005 * depth;
    const cx = W / 2 + (c.x - W / 2) * depth + sx * depth - (o.dx || 0);
    const cy = H / 2 + (c.y - H / 2) * depth + sy * depth - (o.dy || 0);
    const a = z * Math.cos(r), b = z * Math.sin(r);
    return [a, b, -b, a, W / 2 - (a * cx - b * cy), H / 2 - (b * cx + a * cy)];
  }
  const apply = (m, x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
  // Match filmkit.timeline.validate without adding a field to the project's timeline.
  const timelineDuration = TL => TL.duration ?? TL.shots[TL.shots.length - 1]?.end ?? 0;
  const shotStarted = (s, T) => T >= s.start - 1e-9;
  function shotAt(TL, T) {
    let i = 0;
    TL.shots.forEach((s, j) => { if (shotStarted(s, T)) i = j; });
    const shot = TL.shots[i], tr = shot.in || { type: 'cut' }, t = Math.max(0, T - shot.start);
    const r = { i, shot, t, u: t / (shot.end - shot.start), prev: null, mix: 1 };
    if (tr.type === 'dissolve' && i > 0 && t < tr.dur) { r.prev = TL.shots[i - 1]; r.mix = t / tr.dur; }
    return r;
  }
  function fadeAlpha(TL, T) { // black overlay: first-shot fade-in and end_fade
    const s = TL.shots[0], ef = TL.end_fade;
    let a = 0;
    if (s.in && s.in.type === 'fade' && s.in.dur > 0) a = clamp(1 - (T - s.start) / s.in.dur);
    if (ef && ef.dur > 0) {
      const D = timelineDuration(TL), fps = TL.fps, start = ef.start ?? D - ef.dur;
      a = Math.max(a, clamp((T - start) / ef.dur)); // start defaults to duration - dur
      if (typeof fps === 'number' && fps > 0 && D > 0) { // the last rendered frame sits one frame before duration: an end_fade ending exactly at duration still shows credits on it
        const lastT = (Math.floor(D * fps + 0.5) - 1) / fps;
        if (start < lastT && start + ef.dur > lastT + 1e-9 && T >= lastT - 1e-9) a = 1;
      }
    }
    return a;
  }
  function cue(TL, name, shotId) {
    if (!(TL.cues && Object.prototype.hasOwnProperty.call(TL.cues, name))) throw new Error('no cue ' + name);
    const sh = shotId && TL.shots.find(s => s.id === shotId);
    if (shotId && !sh) throw new Error('no shot ' + shotId);
    return TL.cues[name] - (sh ? sh.start : 0);
  }
  const FK = { clamp, lerp, lerpLog, e, ease, prog, onTwos, keys, hash, rand, noise, spline, camMatrix, apply,
    timelineDuration, shotStarted, shotAt, fadeAlpha, cue, fn, mix };
  if (typeof module !== 'undefined' && module.exports) module.exports = FK;
  if (typeof window !== 'undefined') window.FK = Object.assign(window.FK || {}, FK);
})();
