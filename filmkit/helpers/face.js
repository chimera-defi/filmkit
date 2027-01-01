// filmkit face: small procedural edits in SPRITE PIXEL coordinates over a finished sprite (translate to the sprite
// anchor and scale first). Colours are sampled from the art (skin beside the feature, its darkest line pixel); sample
// from the tinted element and the edit takes the tint. Pure in its arguments; samples are cached per element.
(() => {
  const FK = window.FK, cx = new WeakMap(), rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  const data = (el, x, y, w, h) => {
    const iw = Math.trunc(el.naturalWidth || el.width || 0), ih = Math.trunc(el.naturalHeight || el.height || 0);
    x = Math.trunc(x); y = Math.trunc(y); w = Math.trunc(w); h = Math.trunc(h);
    if (!(iw > 0 && ih > 0) || ![x, y, w, h].every(Number.isFinite) || w < 1 || h < 1) return new Uint8ClampedArray(0);
    const x0 = Math.max(0, x), y0 = Math.max(0, y), x1 = Math.min(iw, x + w), y1 = Math.min(ih, y + h);
    if (x1 <= x0 || y1 <= y0) return new Uint8ClampedArray(0);
    let c = cx.get(el);
    if (!c) {
      const k = FK.mk(iw, ih);
      c = k.getContext('2d', { willReadFrequently: true }); c.drawImage(el, 0, 0); cx.set(el, c);
    }
    return c.getImageData(x0, y0, x1 - x0, y1 - y0).data;
  };
  const skin = (el, x, y, r = 3) => { // mean colour of a small box
    const d = data(el, x - r, y - r, 2 * r + 1, 2 * r + 1), s = [0, 0, 0]; let n = 0; // alpha-weighted
    for (let i = 0; i < d.length; i += 4) { n += d[i + 3]; for (let j = 0; j < 3; j++) s[j] += d[i + j] * d[i + 3]; }
    return n ? s.map(v => (v / n) | 0) : [0, 0, 0];
  };
  const ink = (el, x, y, w, h) => { // darkest pixel in the rect = the art's own line colour
    const d = data(el, x, y, w, h); let best = 1e9, o = [20, 14, 12];
    for (let i = 0; i < d.length; i += 4) {
      const s = d[i] + d[i + 1] + d[i + 2];
      if (d[i + 3] >= 128 && s < best) { best = s; o = [d[i], d[i + 1], d[i + 2]]; }
    }
    return o;
  };
  const curve = (P, n) => { // Catmull-Rom path resampled to n + 1 points
    if (P.length < 2) return Array.from({ length: n + 1 }, () => [P[0][0], P[0][1]]);
    const K = P.map((p, j) => [j, p[0], p[1]]);
    return Array.from({ length: n + 1 }, (_, i) => FK.spline(K, (i / n) * (P.length - 1)));
  };
  const path = (g, P) => { g.beginPath(); P.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); };
  const stroke = (g, P, w, col, a = 1, frac = 1, taper = 0.35) => { // tapered pen line along a Catmull-Rom path
    if (!P.length || frac <= 0) return;
    const S = curve(P, 28);
    const m = Math.max(2, Math.min(S.length, Math.round((S.length - 1) * frac) + 1)), A = [], B = [];
    for (let i = 0; i < m; i++) {
      const p = S[i], q = S[Math.min(28, i + 1)], r = S[Math.max(0, i - 1)], dx = q[0] - r[0], dy = q[1] - r[1];
      const d = Math.hypot(dx, dy) || 1, k = Math.min(1, i / 28 / taper, (1 - i / 28) / taper);
      const hw = (w * (0.25 + 0.75 * Math.sin((k * Math.PI) / 2))) / 2;
      A.push([p[0] - (dy / d) * hw, p[1] + (dx / d) * hw]); B.push([p[0] + (dy / d) * hw, p[1] - (dx / d) * hw]);
    }
    g.save(); g.fillStyle = rgba(col, a); path(g, A.concat(B.reverse())); g.closePath(); g.fill(); g.restore();
  };
  const patch = (g, pts, col, a = 1) => { // flat skin patch with a softened rim, to hide a drawn feature
    g.save(); g.fillStyle = rgba(col, a); path(g, pts); g.closePath(); g.fill(); g.lineJoin = 'round';
    for (const [lw, al] of [[7, 0.25], [4, 0.45]]) { g.strokeStyle = rgba(col, a * al); g.lineWidth = lw; g.stroke(); }
    g.restore();
  };
  const brow = (g, x, y, len, o = {}) => { // brow from outer end (x, y) over len px; inner end raised by k * len / 4
    const { dir = 1, k = 0, w = 5, col = [30, 20, 18], a = 0.9 } = o;
    const f = i => [x + dir * len * i, y - ((k * len) / 4) * i * i];
    stroke(g, [0, 0.33, 0.66, 1].map(f), w, col, a, 1, 0.3);
  };
  const mouth = (g, x, y, wd, bend, o = {}) => { // bend > 0 smiles, < 0 frowns
    const P = [-1, -0.5, 0, 0.5, 1].map(i => [x + (i * wd) / 2, y + (bend * (1 - i * i) * wd) / 4]);
    stroke(g, P, o.w || 4.5, o.col || [30, 20, 18], o.a ?? 1, 1, 0.3);
  };
  const tear = (g, P, p, r = 7) => { // bead running down along P; p 0..1; the trail fades toward its start
    if (p <= 0 || !P.length) return;
    const S = curve(P, 40), m = Math.max(1, Math.round((S.length - 1) * Math.min(1, p))), h = S[m];
    g.save(); g.lineCap = 'round';
    for (const [lw, st] of [[r * 0.9, 'rgba(120,150,195,.28)'], [r * 0.55, 'rgba(205,230,250,.55)']]) {
      g.strokeStyle = st; g.lineWidth = lw; path(g, S.slice(0, m + 1)); g.stroke();
    }
    const gr = g.createRadialGradient(h[0] - r * 0.3, h[1] - r * 0.35, 0, h[0], h[1], r * 1.2);
    for (const [p, c] of [[0, '255,255,255,.95'], [0.35, '205,230,250,.8'], [1, '120,155,205,.7']]) {
      gr.addColorStop(p, `rgba(${c})`);
    }
    g.fillStyle = gr; g.beginPath(); g.ellipse(h[0], h[1] + r * 0.2, r * 0.8, r * 1.15, 0, 0, 7); g.fill();
    g.strokeStyle = 'rgba(100,130,180,.5)'; g.lineWidth = 1.2; g.stroke(); // bead rim + highlight dot
    g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.arc(h[0] - r * 0.3, h[1] - r * 0.1, r * 0.22, 0, 7);
    g.fill(); g.restore();
  };
  // wet eye: a second highlight low in the pupil, a glossy sheen, a tear-film lens on the lower lid. c = [x, y] pupil
  // centre, rx/ry its radii, k 0..1, t seconds (highlight twinkles), film = [x0, y0, x1, y1] lid corners, o.sag (5) px
  const wet = (g, c, rx, ry, k, t, film, o = {}) => {
    if (k <= 0) return;
    const [x0, y0, x1, y1] = film, sag = (o.sag ?? 5) * k, mx = (x0 + x1) / 2, my = Math.max(y0, y1) + sag;
    const dot = (a, x, y, w, h, r) => {
      g.fillStyle = `rgba(255,255,255,${a * k})`; g.beginPath(); g.ellipse(x, y, w, h, r, 0, 7); g.fill();
    };
    g.save(); dot(0.9, c[0] + rx * 0.38, c[1] + ry * 0.38, rx * 0.22 * (1 + 0.12 * Math.sin(t * 5)), ry * 0.15, -0.3);
    dot(0.22, c[0], c[1] + ry * 0.2, rx * 0.8, ry * 0.6, 0);
    g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(mx, my + sag, x1, y1); g.quadraticCurveTo(mx, my - 1, x0, y0);
    const gr = g.createLinearGradient(0, y0 - 2, 0, my + 8);
    gr.addColorStop(0, `rgba(225,240,252,${0.85 * k})`); gr.addColorStop(1, `rgba(170,205,235,${0.5 * k})`);
    g.fillStyle = gr; g.fill(); g.lineWidth = 1.6; g.strokeStyle = `rgba(255,255,255,${0.85 * k})`;
    g.beginPath(); g.moveTo(x0 + 4, y0 + 1); g.quadraticCurveTo(mx, my + sag * 0.4 - 1, x1 - 4, y1 + 1);
    g.stroke(); g.restore();
  };
  FK.face = { skin, ink, stroke, patch, brow, mouth, tear, wet };
})();
