// steel_kit.js: shared dark brushed-steel tools_v2 helper (#1a1b1f bg, die-cut cards with cream border + offset shadow).
// Load via manifest.json: "helpers": ["helpers/steel_kit"] (exposes window.KIT and FK.steel). Pure in time.
(() => {
  const FK = window.FK || {}, TAU = Math.PI * 2;
  const hh = FK.hash || ((a, b = 0) => {
    let n = Math.sin(a * 127.1 + b * 311.7) * 43758.5453;
    return n - Math.floor(n);
  });
  const C = {
    ink: '#f4f1ea', dark: '#0e0f12', paper: '#efe9dc',
    orange: '#ff5a1f', cobalt: '#1f43c9', mustard: '#f2c230',
    green: '#2fb36d', coral: '#ff6f61', forest: '#1d4a38',
    oxblood: '#7b1e2b', violet: '#6a3fd0', sky: '#8fc4e8',
    grey: '#9a968c', white: '#f7f4ec', steel: '#1a1b1f', slate: '#26282e',
  };
  const LIGHT = new Set([C.paper, C.white, C.mustard, C.sky, C.coral, C.green, C.orange, C.ink, C.grey]);
  const LIFT = { [C.cobalt]: '#7f9bff', [C.violet]: '#a98bff', [C.forest]: '#58c08f', [C.oxblood]: '#e0707e' };
  let STEEL = null, STEEL_KEY = '', SURF = [];

  const dims = () => [FK.W || 1080, FK.H || 1350];
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const ink = col => (LIGHT.has(col) ? C.dark : C.white);
  const opt = o => (o && typeof o === 'object' ? o : {});
  const mat = g => { // the current transform, or null when the context cannot report one
    const m = g.getTransform && g.getTransform();
    return m && [m.a, m.b, m.c, m.d, m.e, m.f].every(v => typeof v === 'number' && isFinite(v)) ? m : null;
  };
  const map = (m, x, y) => (m ? [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f] : [x, y]);
  const box = (m, x, y, w, h, rot, sc, r = 0) => { // the card in canvas space, so text drawn outside its transform is not darkened
    const co = Math.cos(rot), si = Math.sin(rot);
    const p = [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]]
      .map(([u, v]) => map(m, x + sc * (u * co - v * si), y + sc * (u * si + v * co)));
    // Resolve the text point along the two transformed edges, including mirrored cards.
    const [[a, b], [c, d], , [e, f]] = p;
    const det = (c - a) * (f - b) - (d - b) * (e - a);
    const rad = Math.max(0, Math.min(Number.isFinite(r) ? r : 0, w / 2, h / 2));
    return (tx, ty) => {
      if (!det) return false;
      const u = ((tx - a) * (f - b) - (ty - b) * (e - a)) / det;
      const v = ((ty - b) * (c - a) - (tx - a) * (d - b)) / det;
      const px = u * w, py = v * h;
      if (px < 0 || px > w || py < 0 || py > h) return false;
      const cx = Math.min(Math.max(px, rad), w - rad), cy = Math.min(Math.max(py, rad), h - rad);
      return (px - cx) ** 2 + (py - cy) ** 2 <= rad * rad;
    };
  };

  function bg() {
    const [W, H] = dims(), key = `${W}x${H}`;
    if (STEEL && STEEL_KEY === key) return STEEL;
    const c = FK.mk ? FK.mk(W, H) : Object.assign(document.createElement('canvas'), { width: W, height: H });
    const g = c.getContext('2d');
    g.fillStyle = C.steel;
    g.fillRect(0, 0, W, H);
    for (let i = 0; i < 1700; i++) {
      const y = hh(i, 1) * H, x = hh(i, 2) * W, l = 120 + hh(i, 3) * 700, a = 0.015 + 0.05 * hh(i, 4);
      g.strokeStyle = hh(i, 5) > 0.5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a * 2})`;
      g.lineWidth = 1 + hh(i, 6) * 1.5;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y); g.stroke();
    }
    const cy = H * 0.385, v = g.createRadialGradient(W / 2, cy, Math.min(W, H) * 0.28, W / 2, cy, Math.max(W, H) * 0.74);
    v.addColorStop(0, 'rgba(0,0,0,0)');
    v.addColorStop(1, 'rgba(0,0,0,.55)');
    g.fillStyle = v; g.fillRect(0, 0, W, H);
    STEEL = c; STEEL_KEY = key;
    return c;
  }

  function stroke(g, pts, w, col, p = 1, id = 0, o = {}) {
    o = opt(o);
    if (!Array.isArray(pts) || !(p > 0) || pts.length < 2) return;
    if (!pts.every(pt => pt && Number.isFinite(pt[0]) && Number.isFinite(pt[1]))) return;
    let tot = 0;
    for (let i = 1; i < pts.length; i++) tot += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    let lim = tot * Math.min(1, p);
    g.save();
    g.globalAlpha *= o.a ?? 1;
    g.lineCap = o.cap || 'round';
    g.lineJoin = 'round';
    g.strokeStyle = LIFT[col] || col;
    g.lineWidth = w;
    if (o.dash) g.setLineDash(o.dash);
    g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      if (L <= lim) { g.lineTo(pts[i][0], pts[i][1]); lim -= L; }
      else {
        const f = lim / (L || 1);
        g.lineTo(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f);
        break;
      }
    }
    g.stroke(); g.restore();
  }

  const line = (g, x0, y0, x1, y1, w, col, p = 1, id = 0, o) => stroke(g, [[x0, y0], [x1, y1]], w, col, p, id, o);

  function note(g, x, y, w, h, fill, o = {}) {
    o = opt(o);
    const r = Math.max(0, o.r ?? 22), b = Math.max(0, fill ? (o.border ?? 10) : 0), rot = o.rot || 0, sc = o.sc ?? 1;
    if (sc <= 0.001) return;
    const m = mat(g);
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc); g.globalAlpha *= o.a ?? 1;
    if (fill) {
      g.fillStyle = 'rgba(0,0,0,.5)';
      rr(g, -w / 2 - b + 10, -h / 2 - b + 13, w + 2 * b, h + 2 * b, r + b); g.fill();
      g.fillStyle = o.bc || C.white;
      rr(g, -w / 2 - b, -h / 2 - b, w + 2 * b, h + 2 * b, r + b); g.fill();
      g.fillStyle = fill;
      rr(g, -w / 2, -h / 2, w, h, r); g.fill();
      if (LIGHT.has(fill)) SURF.push(box(m, x, y, w, h, rot, sc, r));
    } else {
      g.strokeStyle = o.scol || C.ink;
      g.lineWidth = o.lw ?? 6;
      if (o.dash) g.setLineDash(o.dash);
      rr(g, -w / 2, -h / 2, w, h, r); g.stroke();
    }
    g.restore();
  }

  function txt(g, s, x, y, px, col = C.ink, o = {}) {
    o = opt(o);
    const [tx, ty] = map(mat(g), x, y - px * 0.3);
    const on = SURF.some(contains => contains(tx, ty));
    if (col === C.ink && on) col = C.dark;
    else if (!on && LIFT[col]) col = LIFT[col];
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc ?? 1, o.sc ?? 1);
    g.font = `${o.w || 900} ${px}px ${o.f || 'Inter, sans-serif'}`;
    g.textAlign = o.al || 'center';
    g.textBaseline = o.bl || 'alphabetic';
    g.globalAlpha *= o.a ?? 1;
    g.fillStyle = col;
    g.fillText(s, 0, 0);
    g.restore();
  }

  function tag(g, s, x, y, w, h, fill, px, o = {}) {
    o = opt(o);
    note(g, x, y, w, h, fill, o);
    const sc = o.sc ?? 1;
    if (sc <= 0.001) return;
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(sc, sc); g.globalAlpha *= o.a ?? 1;
    const sv = SURF; SURF = [];
    txt(g, s, 0, px * 0.35, px, o.tc || (fill ? ink(fill) : C.ink), { f: o.f, w: o.w });
    SURF = sv;
    g.restore();
  }

  function pill(g, s, x, y, fill, px = 34, o = {}) {
    o = opt(o);
    g.save();
    g.font = `${o.w || 900} ${px}px ${o.f || 'Inter, sans-serif'}`;
    const tw = g.measureText(s).width;
    g.restore();
    const h = o.h || Math.round(px * 1.75), w = o.width || Math.round(tw + px * 1.5);
    tag(g, s, x, y, w, h, fill, px, { border: 6, ...o, r: h / 2 });
  }

  const kit = {
    get W() { return dims()[0]; }, get H() { return dims()[1]; },
    C, LIGHT, LIFT, TAU, bg, stroke, line, note, txt, tag, pill, ink,
    setT() { SURF = []; },
  };
  window.KIT = FK.steel = kit;
})();
