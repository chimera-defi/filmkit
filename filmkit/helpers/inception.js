// filmkit helper (opt-in: "inception"): FK.inception = {CROSSING_DOT, foldPoint, anchorDistance, sortFolds, city}.
// The fold algebra is a JS port of Inception-City (https://github.com/msavastano/Inception-City, MIT):
// a hinge line in fabric space bends everything beyond it around a cylinder, and nested folds compose as rigid maps.
// city(g, t, o) draws a procedural Paris-like sheet city through that fold: o.folds, o.cam {pos, target, fov, roll},
// o.seed, o.look ('dusk'|'night'), o.creases, o.sky=false. Pure in t and fold angles; no art, no DOM state.
(() => {
  const FK = window.FK;
  const CROSSING_DOT = 0.9;
  const rotate = (v, nx, nz, c, s) => {
    const vn = v.x * nx + v.z * nz, vu = v.y, tx = v.x - vn * nx, tz = v.z - vn * nz;
    const rn = vn * c - vu * s;
    v.x = tx + rn * nx; v.y = vn * s + vu * c; v.z = tz + rn * nz;
  };
  // FoldShape: {hx, hz, nx, nz, angle, radius}; p and optional basis entries are {x, y, z}, mutated in place.
  const isFold = f => f !== null && typeof f === 'object' &&
    Number.isFinite(f.hx) && Number.isFinite(f.hz) && Number.isFinite(f.nx) && Number.isFinite(f.nz) &&
    Number.isFinite(f.angle) && Number.isFinite(f.radius) && f.radius > 0;
  const foldPoint = (folds, fx, fz, p, basis) => {
    if (!Array.isArray(folds)) return p;
    let cx = 0, cz = 0;
    for (const f of folds) {
      if (!isFold(f)) continue;
      const d = (fx - f.hx) * f.nx + (fz - f.hz) * f.nz;
      if (d <= 0 || f.angle === 0) continue;
      if (cx !== 0 || cz !== 0) {
        if (Math.abs(cx * f.nx + cz * f.nz) < CROSSING_DOT) continue;
      } else { cx = f.nx; cz = f.nz; }
      const sgn = f.angle < 0 ? -1 : 1, absA = Math.abs(f.angle), L = f.radius * absA;
      const shift = Math.min(d, L), a = sgn * Math.min(d / f.radius, absA);
      const c = Math.cos(a), s = Math.sin(a), cy = sgn * f.radius;
      p.x -= shift * f.nx + f.hx; p.y -= cy; p.z -= shift * f.nz + f.hz;
      rotate(p, f.nx, f.nz, c, s);
      p.x += f.hx; p.y += cy; p.z += f.hz;
      if (basis) for (const b of basis) rotate(b, f.nx, f.nz, c, s);
    }
    return p;
  };
  const anchorDistance = f => -(f.hx * f.nx + f.hz * f.nz);
  const sortFolds = folds => (Array.isArray(folds) ? folds.filter(isFold) : []).sort((a, b) =>
    anchorDistance(a) - anchorDistance(b) || (Number.isFinite(a.id) ? a.id : 0) - (Number.isFinite(b.id) ? b.id : 0));

  const LOOKS = {
    dusk: {
      skyTop: [16, 18, 42], skyMid: [92, 62, 120], horizon: [255, 148, 92], ground: [38, 35, 38],
      fog: [168, 112, 108], sun: [255, 224, 170], sunDir: [-0.45, 0.62, -0.36], under: [64, 230, 214],
      wall: [[214, 190, 150], [198, 170, 128], [226, 208, 174], [178, 154, 124], [205, 180, 140]],
      roof: [[64, 78, 98], [78, 90, 108], [52, 64, 84]], road: [36, 40, 50], walk: [72, 66, 62],
      lit: [255, 206, 118], dark: [24, 32, 46], crease: [120, 255, 236], glow: [255, 128, 96],
    },
    night: {
      skyTop: [5, 8, 20], skyMid: [16, 24, 58], horizon: [42, 58, 108], ground: [15, 18, 27],
      fog: [28, 40, 68], sun: [170, 200, 255], sunDir: [0.3, 0.7, -0.3], under: [110, 110, 255],
      wall: [[104, 112, 138], [92, 100, 126], [118, 122, 146], [82, 92, 118], [110, 104, 128]],
      roof: [[32, 40, 58], [42, 48, 66], [26, 34, 52]], road: [16, 20, 30], walk: [34, 38, 50],
      lit: [255, 190, 96], dark: [12, 18, 30], crease: [120, 220, 255], glow: [255, 96, 120],
    },
  };

  const mod = (v, m) => ((v % m) + m) % m;
  const roadDist = v => Math.abs(mod(v + 42, 84) - 42);
  const blend = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const rgb = (c, a = 1) => a < 1 ? `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${a.toFixed(3)})`
    : `rgb(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])})`;
  const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
  const dot = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;
  const cross = (a, b) => ({ x: a.y * b.z - a.z * b.y, y: a.z * b.x - a.x * b.z, z: a.x * b.y - a.y * b.x });
  const norm = v => { const l = Math.hypot(v.x, v.y, v.z) || 1; return { x: v.x / l, y: v.y / l, z: v.z / l }; };
  const mixP = (a, b, u) => ({ x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u, z: a.z + (b.z - a.z) * u });
  const offsetP = (p, n, d) => ({ x: p.x + n.x * d, y: p.y + n.y * d, z: p.z + n.z * d });
  const center4 = pts => ({ x: (pts[0].x + pts[1].x + pts[2].x + pts[3].x) / 4,
    y: (pts[0].y + pts[1].y + pts[2].y + pts[3].y) / 4, z: (pts[0].z + pts[1].z + pts[2].z + pts[3].z) / 4 });

  const LAYOUTS = new Map();
  function layout(seed) {
    if (LAYOUTS.has(seed)) return LAYOUTS.get(seed);
    const R = FK.rand(seed), buildings = [], tiles = [];
    const nWall = LOOKS.dusk.wall.length, nRoof = LOOKS.dusk.roof.length;
    let bid = 0;
    for (let kx = -3; kx <= 3; kx++) for (let kz = 0; kz <= 4; kz++) {
      const cx = 42 + 84 * kx, cz = 42 + 84 * kz;
      for (const ox of [-16, 16]) for (const oz of [-16, 16]) {
        const r = [R(), R(), R(), R(), R(), R(), R()];
        if (r[0] < 0.15) continue;
        const w = 15 + r[1] * 7, d = 15 + r[2] * 7;
        const tall = Math.abs(kx) <= 1 ? 10 : 0;
        const h = 12 + Math.pow(r[3], 1.55) * 50 + tall * r[4];
        const wallIdx = Math.floor(r[5] * nWall), roofIdx = Math.floor(r[6] * nRoof);
        buildings.push({ id: bid++, x0: cx + ox - w / 2, x1: cx + ox + w / 2,
          z0: cz + oz - d / 2, z1: cz + oz + d / 2, h, wallIdx, roofIdx, r, seed: bid * 131 + seed });
      }
    }
    const tile = 21, x0 = -315, x1 = 315, z0 = -126, z1 = 462;
    for (let x = x0; x < x1; x += tile) for (let z = z0; z < z1; z += tile) {
      const cx = x + tile / 2, cz = z + tile / 2;
      const road = roadDist(cx) < 16 || roadDist(cz) < 16;
      const hit = buildings.some(b => cx > b.x0 - 1 && cx < b.x1 + 1 && cz > b.z0 - 1 && cz < b.z1 + 1);
      if (hit) continue;
      const hsh = FK.hash(tiles.length, seed + 7);
      const dash = road && Math.abs(x) < 1e-6 && Math.abs(cz) > 12 && mod(cz / tile, 3) < 1;
      tiles.push({ x, z, s: tile, road, dash, hsh });
    }
    const out = { buildings, tiles, seed, bounds: { x0, x1, z0, z1 } };
    LAYOUTS.set(seed, out);
    return out;
  }

  function makeCam(c) {
    c = Object.assign({ pos: [0, 46, -145], target: [0, 42, 105], fov: 52, roll: 0 },
      c && typeof c === 'object' ? c : {});
    const vec3 = (v, d) => Array.isArray(v) && v.length >= 3 && Number.isFinite(v[0]) &&
      Number.isFinite(v[1]) && Number.isFinite(v[2]) ? v : d;
    const pos = vec3(c.pos, [0, 46, -145]), target = vec3(c.target, [0, 42, 105]);
    const eye = { x: pos[0], y: pos[1], z: pos[2] };
    const dx = target[0] - eye.x, dy = target[1] - eye.y, dz = target[2] - eye.z;
    let f = Math.hypot(dx, dy, dz) > 1e-9 ? norm({ x: dx, y: dy, z: dz }) : { x: 0, y: 0, z: 1 };
    let cr = cross({ x: 0, y: 1, z: 0 }, f);
    if (Math.hypot(cr.x, cr.y, cr.z) < 1e-6) cr = cross({ x: 0, y: 0, z: 1 }, f);
    let r = norm(cr), u = cross(f, r);
    const roll = Number.isFinite(c.roll) ? c.roll : 0;
    if (roll) {
      const cr = Math.cos(roll), sr = Math.sin(roll);
      const r2 = { x: r.x * cr + u.x * sr, y: r.y * cr + u.y * sr, z: r.z * cr + u.z * sr };
      const u2 = { x: u.x * cr - r.x * sr, y: u.y * cr - r.y * sr, z: u.z * cr - r.z * sr };
      r = r2; u = u2;
    }
    const fov = FK.clamp(+c.fov || 52, 1, 179);
    const focal = (FK.H / 2) / Math.tan((fov * Math.PI / 180) / 2);
    return { eye, f, r, u, focal };
  }
  const toCam = (p, cam) => {
    const d = sub(p, cam.eye);
    return [dot(d, cam.r), dot(d, cam.u), dot(d, cam.f)];
  };
  const project = (p, cam) => [FK.W / 2 + cam.focal * p[0] / p[2], FK.H / 2 - cam.focal * p[1] / p[2]];
  const clipNear = (pts, near = 1) => {
    const out = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length], ain = a[2] >= near, bin = b[2] >= near;
      if (ain) out.push(a);
      if (ain !== bin) {
        const t = (near - a[2]) / (b[2] - a[2]);
        out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, near]);
      }
    }
    return out;
  };

  function drawSky(g, look) {
    const W = FK.W, H = FK.H;
    const lg = g.createLinearGradient(0, 0, 0, H);
    lg.addColorStop(0, rgb(look.skyTop)); lg.addColorStop(0.52, rgb(look.skyMid));
    lg.addColorStop(0.72, rgb(look.horizon)); lg.addColorStop(1, rgb(look.ground));
    g.fillStyle = lg; g.fillRect(0, 0, W, H);
    const sx = W * 0.5, sy = H * 0.68;
    const rg = g.createRadialGradient(sx, sy, 0, sx, sy, H * 0.62);
    rg.addColorStop(0, rgb(look.sun, 0.85)); rg.addColorStop(0.16, rgb(look.glow, 0.34));
    rg.addColorStop(0.55, rgb(look.glow, 0.08)); rg.addColorStop(1, rgb(look.glow, 0));
    g.fillStyle = rg; g.fillRect(0, 0, W, H);
    g.fillStyle = rgb(look.sun, 0.9); g.beginPath(); g.arc(sx, sy, H * 0.055, 0, Math.PI * 2); g.fill();
  }

  const WALLS = [[0, 1], [1, 2], [2, 3], [3, 0]];
  function city(g, t, o = {}) {
    if (!o || typeof o !== 'object') o = {};
    const look = Object.prototype.hasOwnProperty.call(LOOKS, o.look) ? LOOKS[o.look] : LOOKS.dusk;
    const seed = typeof o.seed === 'number' && Number.isFinite(o.seed) ? o.seed : 527;
    const L = layout(seed);
    const raw = typeof o.folds === 'function' ? o.folds(t) : o.folds;
    const folds = sortFolds(raw);
    const cam = makeCam(o.cam);
    const sunDir = norm({ x: look.sunDir[0], y: look.sunDir[1], z: look.sunDir[2] });
    g.save();
    const faces = [];
    if (o.sky !== false) drawSky(g, look);

    const foldPt = (fx, fz, x, y, z) => foldPoint(folds, fx, fz, { x, y, z });
    const screenPts = (worldPts) => {
      const cp = clipNear(worldPts.map(p => toCam(p, cam)));
      if (cp.length < 3) return null;
      let depth = 0;
      for (const p of cp) depth += p[2];
      depth /= cp.length;
      if (depth > 760) return null;
      const out = cp.map(p => project(p, cam));
      return { pts: out, depth };
    };

    for (const tile of L.tiles) {
      const { x, z, s } = tile, cx = x + s / 2, cz = z + s / 2;
      const cs = [[x, z], [x + s, z], [x + s, z + s], [x, z + s]];
      const fp = cs.map(([px, pz]) => foldPt(px, pz, px, 0, pz));
      const upv = { x: 0, y: 1, z: 0 };
      foldPoint(folds, cx, cz, { x: cx, y: 0, z: cz }, [upv]);
      const under = Math.max(0, -upv.y);
      let col = tile.road ? look.road : look.walk;
      const v = (tile.hsh - 0.5) * 18 * (tile.road ? 0.5 : 1);
      col = [col[0] + v, col[1] + v, col[2] + v];
      if (under > 0.02) col = blend(col, look.under, Math.min(1, under * 0.94));
      const fc = center4(fp);
      const dist = Math.hypot(fc.x - cam.eye.x, fc.y - cam.eye.y, fc.z - cam.eye.z);
      const fog = FK.clamp((dist - 180) / 520);
      col = blend(col, look.fog, fog * (under > 0.02 ? 0.38 : 0.72));
      const deco = [];
      if (tile.dash) {
        const dx = x; // the boulevard centreline lies on this tile's inner edge
        const dqs = [[dx - 0.45, cz - 4.5], [dx + 0.45, cz - 4.5], [dx + 0.45, cz + 4.5], [dx - 0.45, cz + 4.5]]
          .map(([px, pz]) => foldPt(px, pz, px, 0.12, pz));
        const dc = blend(blend(look.lit, look.under, under), look.fog, fog * 0.7);
        deco.push({ pts: dqs, fill: rgb(dc, 0.72) });
      }
      const sp = screenPts(fp);
      if (!sp) continue;
      const dec = [];
      for (const d of deco) {
        const sd = screenPts(d.pts);
        if (sd) dec.push({ pts: sd.pts, fill: d.fill });
      }
      faces.push({ pts: sp.pts, fill: rgb(col), depth: sp.depth, deco: dec, seam: true });
    }

    for (const b of L.buildings) {
      const fab = [[b.x0, b.z0], [b.x1, b.z0], [b.x1, b.z1], [b.x0, b.z1]];
      const B = fab.map(([fx, fz]) => foldPt(fx, fz, fx, 0, fz));
      const T = fab.map(([fx, fz]) => foldPt(fx, fz, fx, b.h, fz));
      const boxC = { x: 0, y: 0, z: 0 };
      for (const p of [...B, ...T]) { boxC.x += p.x / 8; boxC.y += p.y / 8; boxC.z += p.z / 8; }
      const distB = Math.hypot(boxC.x - cam.eye.x, boxC.y - cam.eye.y, boxC.z - cam.eye.z);
      const fog = FK.clamp((distB - 180) / 520), fogMix = fog * 0.72;
      const addFace = (pts, baseCol, normal, deco, seam) => {
        const fc = center4(pts);
        if (dot(normal, sub(cam.eye, fc)) <= 0) return;
        const lam = 0.58 + 0.42 * Math.max(0, dot(normal, sunDir));
        const shade = FK.clamp(lam, 0, 1.25);
        const fill = rgb(blend([baseCol[0] * shade, baseCol[1] * shade, baseCol[2] * shade], look.fog, fogMix));
        const sp = screenPts(pts);
        if (!sp) return;
        const dec = [];
        for (const d of deco) {
          const sd = screenPts(d.pts);
          if (sd) dec.push({ pts: sd.pts, fill: rgb(blend(d.col, look.fog, Math.min(0.9, fogMix + 0.12)), d.a ?? 1) });
        }
        faces.push({ pts: sp.pts, depth: sp.depth, fill, deco: dec, seam });
      };
      for (let k = 0; k < 4; k++) {
        const [a, c] = WALLS[k];
        const pts = [B[a], B[c], T[c], T[a]];
        let n = norm(cross(sub(pts[1], pts[0]), sub(pts[3], pts[0])));
        const fc = center4(pts);
        if (dot(n, sub(fc, boxC)) < 0) n = { x: -n.x, y: -n.y, z: -n.z };
        const visible = dot(n, sub(cam.eye, fc)) > 0;
        if (!visible) continue;
        const deco = [];
        const width = k % 2 === 0 ? (b.x1 - b.x0) : (b.z1 - b.z0);
        const floors = Math.max(1, Math.floor((b.h - 2) / 6.8)), cols = Math.max(1, Math.floor((width - 2) / 4.6));
        const va = 2.4 / b.h, vb = 1 - 1.4 / b.h, ua = 1.6 / width, ub = 1 - 1.6 / width;
        for (let fl = 0; fl < floors; fl++) for (let cl = 0; cl < cols; cl++) {
          const r0 = FK.hash(fl * 17 + cl * 31 + k * 7, b.seed), r1 = FK.hash(fl * 11 + cl * 13 + k * 3, b.seed + 91);
          const u0 = ua + (ub - ua) * (cl + 0.12 + r0 * 0.06) / cols;
          const u1 = ua + (ub - ua) * (cl + 0.88 - r0 * 0.06) / cols;
          const v0 = va + (vb - va) * (fl + 0.18 + r1 * 0.04) / floors;
          const v1 = va + (vb - va) * (fl + 0.82 - r1 * 0.04) / floors;
          const wp = (u, v) => offsetP(mixP(mixP(pts[0], pts[1], u), mixP(pts[3], pts[2], u), v), n, 0.14);
          const lit = FK.hash(fl * 7 + cl * 19 + k * 5, b.seed + 200) < (o.lit ?? 0.36);
          const flick = lit && FK.hash(fl * 3 + cl * 5, b.seed + 300) < 0.12;
          const col = lit ? look.lit : look.dark;
          const a = lit ? (flick ? 0.62 + 0.28 * Math.sin(t * 3.1 + b.id * 2.7 + fl + cl) : 0.92) : 0.86;
          deco.push({ pts: [wp(u0, v0), wp(u1, v0), wp(u1, v1), wp(u0, v1)], col, a });
        }
        const base = look.wall[b.wallIdx % look.wall.length].map((c, i) => c * (0.9 + 0.2 * b.r[i]));
        addFace(pts, base, n, deco, true);
      }
      const roofN = norm(cross(sub(T[1], T[0]), sub(T[3], T[0])));
      const rfc = center4(T);
      const rn = dot(roofN, sub(rfc, boxC)) < 0 ? { x: -roofN.x, y: -roofN.y, z: -roofN.z } : roofN;
      addFace(T, look.roof[b.roofIdx % look.roof.length], rn, [], true);
    }

    faces.sort((a, b) => b.depth - a.depth);
    g.lineJoin = 'round';
    for (const f of faces) {
      g.beginPath();
      for (let i = 0; i < f.pts.length; i++) {
        const p = f.pts[i];
        if (i === 0) g.moveTo(p[0], p[1]); else g.lineTo(p[0], p[1]);
      }
      g.closePath(); g.fillStyle = f.fill; g.fill();
      if (f.seam) { g.strokeStyle = f.fill; g.lineWidth = 0.75; g.stroke(); }
      for (const d of f.deco) {
        g.beginPath();
        for (let i = 0; i < d.pts.length; i++) {
          const p = d.pts[i];
          if (i === 0) g.moveTo(p[0], p[1]); else g.lineTo(p[0], p[1]);
        }
        g.closePath(); g.fillStyle = d.fill; g.fill();
      }
    }

    if (o.creases !== false) {
      g.save(); g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
      for (const f of folds) {
        if (Math.abs(f.angle) < 0.03) continue;
        const tx = -f.nz, tz = f.nx, B = L.bounds;
        let s0 = -Infinity, s1 = Infinity;
        const slab = (origin, dir, lo, hi) => {
          if (Math.abs(dir) < 1e-12) return origin >= lo && origin <= hi;
          const a = (lo - origin) / dir, b = (hi - origin) / dir;
          s0 = Math.max(s0, Math.min(a, b)); s1 = Math.min(s1, Math.max(a, b));
          return s0 <= s1;
        };
        if (!slab(f.hx, tx, B.x0, B.x1) || !slab(f.hz, tz, B.z0, B.z1)) continue;
        const steps = Math.max(1, Math.ceil((s1 - s0) / 28));
        const runs = [];
        let run = null, prev = null;
        for (let i = 0; i <= steps; i++) {
          const s = s0 + (s1 - s0) * i / steps;
          const x = f.hx + tx * s, z = f.hz + tz * s;
          const p = foldPt(x, z, x, 0.35, z), c = toCam(p, cam);
          if (prev) {
            const ain = prev[2] >= 1, bin = c[2] >= 1;
            if (ain !== bin) {
              const t = (1 - prev[2]) / (c[2] - prev[2]);
              const cp = project([prev[0] + (c[0] - prev[0]) * t, prev[1] + (c[1] - prev[1]) * t, 1], cam);
              if (ain) { run.push(cp); runs.push(run); run = null; }
              else run = [cp];
            }
          }
          if (c[2] >= 1) { (run || (run = [])).push(project(c, cam)); }
          else if (run) { runs.push(run); run = null; }
          prev = c;
        }
        if (run) runs.push(run);
        for (let pass = 0; pass < 2; pass++) {
          g.beginPath();
          for (const r of runs) for (let i = 0; i < r.length; i++) {
            if (i === 0) g.moveTo(r[i][0], r[i][1]);
            else g.lineTo(r[i][0], r[i][1]);
          }
          g.strokeStyle = rgb(look.crease, pass ? 0.9 : 0.25);
          g.lineWidth = pass ? 1.8 : 7; g.stroke();
        }
      }
      g.restore();
    }
    g.restore();
  }

  FK.inception = { CROSSING_DOT, foldPoint, anchorDistance, sortFolds, LOOKS, city };
})();
