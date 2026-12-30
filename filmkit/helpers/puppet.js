// filmkit helper (opt-in: "puppet"): a nested cutout puppet from ONE sprite, plus hand-made motion curves (older engine rig).
// FK.rig.part turns one sprite about one pivot; FK.puppet.part cuts several polygons out of one sprite, erases them from the base and
// redraws each about its own pivot, children riding their parent (ears on a head on a body). Pure in t, canvases cached by key.
//  FK.puppet.part(g, id, x, y, o, parts)  o = FK.sprite placement (s|sx,sy, rot, flip, a, op, fx,fy|ax,ay, frame, tint) + src (canvas
//    instead of the manifest sprite) + key (cache id, REQUIRED with src).
//    parts: [{poly: [[x, y], ...] in sprite px (extend 15-25 px past the joint: an overlap skirt), erase: poly cut from the base (default
//    poly; smaller than poly so the body keeps the overlap), pivot: [px, py], rot (rad), dx, dy, sx, sy, of: index of an earlier parent part,
//    attach: fn(g) draws under the part's transform}]. Keep |rot| under ~0.09 rad (5 degrees) or a gap opens at the joint.
//  Curves (angles in rad, px at 1080p; stepped on twos at o.fps = 12 unless noted):
//  nod(t, {amp: 2 deg, period: 3.2, seed, pulse: true, ph}) head angle: slow drift plus a quick dip every period s (negative = face down)
//  breath(t, {amp: .007, rate: .38 Hz, ph}) scale delta;  flick(t, seed, {every: 3.4, p: .85, dur: .34}) damped wiggle -1..1 at hashed times
//  crank(t, rps, fps = 12) pedal phase in turns 0..1;  blink(t, {seed, every: 4, dur: .2, double: .15, first}) 0..1 (smooth, cached times)
//  life(t, {seed, ph, chest: 3.5, bob: 4, tilt: 1.4 deg, period: 2.6, every, blinkDur, double, first}) smooth idle:
//    {chest, shoulder, headDy (+ = down), headRot, sway -1..1, blink}
//  lid(g, {x, y, rx, ry, k, skin: '#hex'|[r,g,b], ink, rot, a}) skin lid sliding down over an eye + lash line (a sprite without a closed eye)
(() => {
  const FK = window.FK, TAU = Math.PI * 2, D = Math.PI / 180, cache = new Map();
  const path = (x, poly) => { x.beginPath(); poly.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); x.closePath(); };
  function build(el, parts) {
    const w = el.naturalWidth || el.width, h = el.naturalHeight || el.height, base = FK.mk(w, h), bx = base.getContext('2d');
    bx.drawImage(el, 0, 0); bx.globalCompositeOperation = 'destination-out'; bx.fillStyle = '#000';
    parts.forEach(p => { path(bx, p.erase || p.poly); bx.fill(); });
    const under = parts.map((p, i) => { const a = []; for (let c = i, q = p.of; Number.isInteger(q) && q >= 0 && q < c; c = q, q = parts[q].of) a.push(q); return a; });
    const cuts = parts.map((p, i) => {
      const xs = p.poly.map(q => q[0]), ys = p.poly.map(q => q[1]);
      const x0 = Math.max(0, Math.floor(Math.min(...xs))), y0 = Math.max(0, Math.floor(Math.min(...ys)));
      const x1 = Math.min(w, Math.ceil(Math.max(...xs))), y1 = Math.min(h, Math.ceil(Math.max(...ys)));
      const c = FK.mk(x1 - x0, y1 - y0), x = c.getContext('2d');
      x.translate(-x0, -y0); x.save(); path(x, p.poly); x.clip(); x.drawImage(el, 0, 0); x.restore();
      x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000';
      parts.forEach((q, j) => { if (under[j].includes(i)) { path(x, q.erase || q.poly); x.fill(); } }); // descendants draw separately
      return { c, x0, y0 };
    });
    return { base, cuts };
  }
  function part(g, id, x, y, o = {}, parts = []) {
    const a = FK.A[id];
    let el = o.src || (a && (a.frames ? a.frames[o.frame || 0] : a.el));
    if (!el) throw new Error('puppet.part: no sprite ' + id);
    const key0 = (o.key || id) + '#' + (o.frame || 0) + (o.tint ? '|t' + o.tint.c + o.tint.a + o.tint.mode : '');
    if (o.tint && !o.src) el = FK.tinted(key0, el, o.tint.c, o.tint.a, o.tint.mode);
    const key = key0 + '|' + parts.map(p => p.poly.join() + '/' + (p.erase ? p.erase.join() : '') + '/' + (p.of ?? '')).join('|');
    let b = cache.get(key); if (!b) cache.set(key, (b = build(el, parts)));
    const w = el.naturalWidth || el.width, h = el.naturalHeight || el.height, m = (a && a.m) || {};
    const ax = o.ax ?? (o.fx != null ? o.fx * w : m.ax ?? (m.fx ?? 0.5) * w);
    const ay = o.ay ?? (o.fy != null ? o.fy * h : m.ay ?? (m.fy ?? 1) * h);
    g.save(); FK.place(g, x, y, o); if (o.a != null) g.globalAlpha = o.a; if (o.op) g.globalCompositeOperation = o.op;
    g.translate(-ax, -ay); g.drawImage(b.base, 0, 0);
    const T = [];
    parts.forEach((p, i) => {
      g.save();
      const pm = Number.isInteger(p.of) && p.of >= 0 && p.of < i ? T[p.of] : null; // a missing, forward or cyclic parent falls back to the root pose
      if (pm) g.setTransform(pm); // the parent's final matrix (already holds the sprite placement)
      const [px, py] = p.pivot || [0, 0];
      g.translate((p.dx || 0) + px, (p.dy || 0) + py); if (p.rot) g.rotate(p.rot); g.scale(p.sx ?? 1, p.sy ?? 1); g.translate(-px, -py);
      T[i] = g.getTransform(); const c = b.cuts[i]; g.drawImage(c.c, c.x0, c.y0);
      if (p.attach) p.attach(g);
      g.restore();
    });
    g.restore();
  }
  const tw = (t, fps) => Math.floor(t * (fps || 12) + 1e-6) / (fps || 12);
  const nod = (t, o = {}) => {
    t = tw(t, o.fps); const amp = (o.amp ?? 2) * D, per = o.period ?? 3.2, sd = o.seed ?? 0, ph = o.ph ?? 0;
    let v = 0.45 * Math.sin(TAU * t / (per * 2.3) + ph + sd) + 0.3 * Math.sin(TAU * t / (per * 0.83) + 1.7 + sd * 2);
    if (o.pulse !== false) {
      const k = Math.floor(t / per), ts = k * per + (0.2 + 0.55 * FK.hash(k, sd)) * per, u = (t - ts) / 0.55;
      if (FK.hash(k, sd + 5) < 0.8 && u > 0 && u < 1) v -= 1.1 * Math.pow(Math.sin(Math.PI * u), 2) * (u < 0.5 ? 1 : 0.85);
    }
    return v * amp;
  };
  const breath = (t, o = {}) => {
    t = tw(t, o.fps); const p = TAU * ((o.rate ?? 0.38) * t + (o.ph || 0));
    return (o.amp ?? 0.007) * (Math.sin(p) + 0.25 * Math.sin(2 * p)) / 1.15;
  };
  const flick = (t, seed = 0, o = {}) => {
    t = tw(t, o.fps); const ev = o.every ?? 3.4, dur = o.dur ?? 0.34, k = Math.floor(t / ev);
    const u = (t - (k * ev + (0.2 + 0.6 * FK.hash(k, seed)) * ev)) / dur;
    if (FK.hash(k, seed + 7) > (o.p ?? 0.85) || u < 0 || u >= 1) return 0;
    return Math.sin(TAU * 1.6 * u) * Math.pow(1 - u, 1.2);
  };
  const crank = (t, rps, fps = 12) => { const v = tw(t, fps) * rps; return v - Math.floor(v); };
  const smooth = x => x * x * (3 - 2 * x);
  const breathCurve = p => { p -= Math.floor(p); return p < 0.4 ? smooth(p / 0.4) : 1 - smooth((p - 0.4) / 0.6); }; // in 40 % / out 60 %
  const blink = (t, o = {}) => {
    const ev = o.every ?? 4, sd = o.seed ?? 0, dur = o.dur ?? 0.2, key = 'bl|' + ev + '|' + sd + '|' + (o.first ?? '');
    let T = cache.get(key);
    if (!T) {
      T = [o.first ?? FK.hash(0, sd + 31) * ev + 1.2];
      for (let i = 1; i < 200; i++) T.push(T[i - 1] + ev * (0.75 + 0.5 * FK.hash(i, sd + 17)));
      cache.set(key, T);
    }
    for (let i = T.length; i < 1e5 && T[T.length - 1] < t + 0.1; i++) T.push(T[i - 1] + ev * (0.75 + 0.5 * FK.hash(i, sd + 17)));
    let v = 0;
    for (let i = 0; i < T.length && T[i] < t + 0.1; i++) {
      for (const d of (o.double ?? 0.15) > FK.hash(i, sd + 3) ? [0, dur + 0.12] : [0]) {
        const u = t - T[i] - d; if (u < 0 || u > dur) continue;
        const c = u < dur * 0.25 ? smooth(u / (dur * 0.25)) : u < dur * 0.45 ? 1 : 1 - smooth((u - dur * 0.45) / (dur * 0.55));
        if (c > v) v = c;
      }
    }
    return v;
  };
  const life = (t, o = {}) => {
    const per = o.period ?? 2.6, ph = o.ph ?? 0, sd = o.seed ?? 0, br = breathCurve((t + ph) / per) - 0.45;
    return {
      chest: br * (o.chest ?? 3.5),
      shoulder: Math.sin(TAU * (t + ph - 0.25) / per) * (o.chest ?? 3.5) * 0.45,
      headDy: -(br * (o.bob ?? 4)) * 1.3 + 1.4 * Math.sin(TAU * t / 5.3 + sd),
      headRot: (o.tilt ?? 1.4) * D * (0.6 * Math.sin(TAU * t / (per * 1.9) + sd) + 0.4 * Math.sin(TAU * t / 3.7 + 1.1 + sd * 2)),
      sway: 0.6 * Math.sin(TAU * t / 2.3 + sd) + 0.4 * Math.sin(TAU * t / 1.37 + 2 + sd),
      blink: blink(t, { seed: sd, every: o.every, dur: o.blinkDur, double: o.double, first: o.first }),
    };
  };
  const lid = (g, o) => {
    const k = FK.clamp(o.k || 0); if (k <= 0.02) return;
    const skin = o.skin ?? '#e8b894', c = typeof skin === 'string' ? skin : `rgb(${skin.join(',')})`, rx = o.rx, ry = o.ry, h = ry * 2 * k;
    g.save(); g.translate(o.x, o.y); if (o.rot) g.rotate(o.rot); if (o.a != null) g.globalAlpha = o.a;
    g.beginPath(); g.ellipse(0, 0, rx * 1.08, ry * 1.12, 0, 0, 7); g.clip();
    g.fillStyle = c; g.fillRect(-rx * 1.2, -ry * 1.3, rx * 2.4, ry * 1.3 + h - ry); // lid slides down from the top
    g.strokeStyle = o.ink || '#2a1812'; g.lineWidth = Math.max(1.5, ry * 0.28); g.lineCap = 'round'; g.beginPath();
    const yl = -ry * 0.1 + h - ry * 0.9; g.moveTo(-rx, yl); g.quadraticCurveTo(0, yl + ry * 0.45 * k, rx, yl); g.stroke(); // lash line
    g.restore();
  };
  FK.puppet = { part, nod, breath, flick, crank, blink, life, lid, tw };
})();
