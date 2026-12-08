// kit.js: dark brushed-steel tools_v2 family — flat saturated die-cut cards with cream border,
// hard offset shadow, heavy crisp type, straight strokes. No wobble, no glow. Pure in time.
(() => {
  const W = 1080, H = 1350, TAU = Math.PI * 2, hh = FK.hash;
  const C = {
    ink: '#f4f1ea', dark: '#0e0f12', paper: '#efe9dc',
    orange: '#ff5a1f', cobalt: '#1f43c9', mustard: '#f2c230',
    green: '#2fb36d', coral: '#ff6f61', forest: '#1d4a38',
    oxblood: '#7b1e2b', violet: '#6a3fd0', sky: '#8fc4e8',
    grey: '#9a968c', white: '#f7f4ec', steel: '#1a1b1f',
    slate: '#26282e'
  };
  const LIGHT = new Set([C.paper, C.white, C.mustard, C.sky, C.coral, C.green, C.orange, C.ink, C.grey]);
  const LIFT = { [C.cobalt]: '#7f9bff', [C.violet]: '#a98bff', [C.forest]: '#58c08f', [C.oxblood]: '#e0707e' };
  let STEEL = null, SURF = [];

  function steel() {
    const c = FK.mk(W, H), g = c.getContext('2d');
    g.fillStyle = C.steel;
    g.fillRect(0, 0, W, H);
    for (let i = 0; i < 1700; i++) {
      const y = hh(i, 1) * H, x = hh(i, 2) * W, l = 120 + hh(i, 3) * 700, a = .015 + .05 * hh(i, 4);
      g.strokeStyle = hh(i, 5) > .5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a * 2})`;
      g.lineWidth = 1 + hh(i, 6) * 1.5;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y); g.stroke();
    }
    const v = g.createRadialGradient(W / 2, 520, 300, W / 2, 520, 1000);
    v.addColorStop(0, 'rgba(0,0,0,0)');
    v.addColorStop(1, 'rgba(0,0,0,.55)');
    g.fillStyle = v; g.fillRect(0, 0, W, H);
    return c;
  }

  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };

  function stroke(g, pts, w, col, p = 1, id = 0, o = {}) {
    if (p <= 0) return;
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
        const f = lim / L;
        g.lineTo(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f);
        break;
      }
    }
    g.stroke(); g.restore();
  }

  const line = (g, x0, y0, x1, y1, w, col, p = 1, id = 0, o) => stroke(g, [[x0, y0], [x1, y1]], w, col, p, id, o);

  function note(g, x, y, w, h, fill, o = {}) {
    const r = o.r ?? 22, b = fill ? (o.border ?? 10) : 0, rot = o.rot || 0, sc = o.sc ?? 1;
    if (sc <= 0.001) return;
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc); g.globalAlpha *= o.a ?? 1;
    if (fill) {
      g.fillStyle = 'rgba(0,0,0,.5)';
      rr(g, -w / 2 - b + 10, -h / 2 - b + 13, w + 2 * b, h + 2 * b, r + b); g.fill();
      g.fillStyle = o.bc || '#f7f4ec';
      rr(g, -w / 2 - b, -h / 2 - b, w + 2 * b, h + 2 * b, r + b); g.fill();
      g.fillStyle = fill;
      rr(g, -w / 2, -h / 2, w, h, r); g.fill();
      if (LIGHT.has(fill)) SURF.push([x - w * sc / 2, y - h * sc / 2, x + w * sc / 2, y + h * sc / 2]);
    } else {
      g.strokeStyle = o.scol || C.ink;
      g.lineWidth = o.lw ?? 6;
      if (o.dash) g.setLineDash(o.dash);
      rr(g, -w / 2, -h / 2, w, h, r); g.stroke();
    }
    g.restore();
  }

  function txt(g, s, x, y, px, col = C.ink, o = {}) {
    const on = SURF.some(([a, b, c, d]) => x >= a && x <= c && y - px * .3 >= b && y - px * .3 <= d);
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

  const ink = col => (LIGHT.has(col) ? C.dark : C.white);

  function tag(g, s, x, y, w, h, fill, px, o = {}) {
    note(g, x, y, w, h, fill, o);
    const sc = o.sc ?? 1;
    if (sc <= 0.001) return;
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(sc, sc); g.globalAlpha *= o.a ?? 1;
    const c = o.tc || (fill ? ink(fill) : C.ink);
    const sv = SURF; SURF = [];
    txt(g, s, 0, px * .35, px, c, { f: o.f, w: o.w });
    SURF = sv;
    g.restore();
  }

  // Running thirds score header shared across s02-s04: count = 1, 2, or 3 active thirds
  function scoreBar(g, count, totalLabel) {
    const y = 118, cw = 134, ch = 80, step = 206;
    const x0 = 142;
    for (let i = 0; i < 3; i++) {
      const cx = x0 + i * step;
      const active = i < count;
      const fill = active ? (i === 0 ? C.orange : i === 1 ? C.mustard : C.green) : null;
      if (active) {
        tag(g, '1/3', cx, y, cw, ch, fill, 46, { border: 7, r: 16 });
      } else {
        note(g, cx, y, cw, ch, null, { lw: 5, dash: [12, 10], scol: 'rgba(244,241,234,0.32)', r: 16 });
        txt(g, '1/3', cx, y + 16, 42, 'rgba(244,241,234,0.28)');
      }
      if (i < 2) txt(g, '+', cx + step / 2, y + 16, 46, C.ink);
    }
    txt(g, '=', 682, y + 16, 48, C.ink);
    tag(g, totalLabel, 845, y, 200, ch, C.cobalt, 46, { border: 7, r: 16, tc: C.white });
  }

  window.KIT = { W, H, C, TAU, stroke, line, note, txt, tag, ink, scoreBar, bg: () => (STEEL = STEEL || steel()), setT() { SURF = []; } };
})();
