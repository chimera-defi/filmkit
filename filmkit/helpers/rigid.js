// filmkit helper (opt-in: "rigid"): a rigid vehicle in fitted perspective: R = FK.rigid(cam, S), then R.draw(g, sN, o).
// cam {f, cx, cy, vpx, rails, gauge}; S {id, F0, FC, gap, carLen, half, step, hBody, hBelt, rows}; docs/CANVAS.md.
(() => {
  const FK = window.FK, cl = FK.clamp;
  const cnt = (v, d, max) => Number.isFinite(v) && v > 0 ? Math.min(Math.floor(v), max) : d; // bounded count
  const MAX_COLS = 8192; // bounded columns per draw
  const lin = (p, x) => { // piecewise-linear [[x, y], ...]
    let i = 0; while (i < p.length - 2 && x > p[i + 1][0]) i++;
    return p[i][1] + (p[i + 1][1] - p[i][1]) * (x - p[i][0]) / (p[i + 1][0] - p[i][0]);
  };
  const sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
  const poly = (g, pts) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
  g.closePath(); };
  const fresh = (k, g) => { // scratch canvas the size of g, cleared, carrying g's transform
    const c = g.canvas, x = k.getContext('2d');
    if (k.width !== c.width || k.height !== c.height) { k.width = c.width; k.height = c.height; }
    x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, k.width, k.height);
    x.setTransform(g.getTransform()); x.imageSmoothingQuality = 'high';
    return x;
  };
  const rigid = (cam, S) => {
    const { f, cx, cy, vpx } = cam, phi = Math.atan2(vpx - cx, f), sn = Math.sin(phi), cs = Math.cos(phi);
    const [xn, xf, yr] = cam.rails, dy = yr - cy;
    const h = (cam.gauge || 1.435) * dy / ((xn - xf) * cs), C0 = [((xn + xf) / 2 - cx) * h / dy, f * h / dy];
    const C = s => [C0[0] + s * sn, C0[1] + s * cs], N = [cs, -sn];
    const proj = (X, Y, Z) => [cx + f * X / Z, cy + f * (h - Y) / Z];
    const { F0, FC, gap: [g1, g2], half = 1.3, step: ST = 5, hBody = 1, hBelt = 2 } = S, LC = S.carLen ?? 12;
    if (!Number.isFinite(ST) || ST <= 0 || ![F0, FC, g1, g2].every(x => Number.isFinite(x) && x + ST > x)) {
      throw new RangeError("rigid: step must advance finite column coordinates");
    }
    const cols = (a, b) => Math.max(0, Math.ceil((b - a) / ST));
    if ([cols(F0, FC), cols(FC, g1), cols(g1, g2)].some(n => !Number.isFinite(n) || n > MAX_COLS)) {
      throw new RangeError("rigid: step too small for column span");
    }
    // A half-ULP step can advance an odd significand once, then round back to the even one.
    const advance = x => {
      const next = x + ST;
      if (next === x) throw new RangeError("rigid: step stopped advancing column coordinates");
      return next;
    };
    const Yof = (a, ys) => (ys <= a.bb ? hBody + (hBelt - hBody) * (a.bb - ys) / (a.bb - a.belt)
      : hBody * (1 - (ys - a.bb) / (a.rail - a.bb)));
    // X, Z of a column's vertical line: front (l undefined) across the nose, side l m behind it
    const pos = (sN, xs, l) => {
      const lam = -half + 2 * half * (xs - F0) / (FC - F0), c = C(l === undefined ? sN : sN + l),
        m = l === undefined ? lam : half;
      return [c[0] + m * N[0], c[1] + m * N[1]];
    };
    const sideCols = (cars, step) => { // [xs, w, l] for car 1, then (cars - 1) repeats of the middle segment
      const out = [];
      for (let xs = FC; xs < g1; xs = advance(xs)) out.push([xs, Math.min(step, g1 - xs), LC * (xs - FC) / (g1 - FC)]);
      for (let c = 1; c < cars; c++) {
        for (let xs = g1; xs < g2; xs = advance(xs)) {
          out.push([xs, Math.min(step, g2 - xs), LC * (c + (xs - g1) / (g2 - g1))]);
        }
      }
      return out;
    };
    // one column [xs, xs + w] between 3D points p0, p1; two stretched halves
    const strip = (g, T, xs, w, p0, p1, bob) => {
      if (![p0[0], p0[1], p1[0], p1[1]].every(Number.isFinite) || p0[1] < 0.6 || p1[1] < 0.6) return null;
      const a = S.rows(xs + w / 2), xa = cx + f * p0[0] / p0[1], xb = cx + f * p1[0] / p1[1], Zm = (p0[1] + p1[1]) / 2;
      const sy = ys => cy + f * (h - Yof(a, ys) - bob) / Zm, x0 = Math.min(xa, xb), dw = Math.abs(xb - xa) + 0.7;
      const y0 = sy(0), y1 = sy(a.bb), y2 = sy(T.naturalHeight);
      g.drawImage(T, xs, 0, w, a.bb, x0, y0, dw, y1 - y0 + 0.4);
      g.drawImage(T, xs, a.bb, w, T.naturalHeight - a.bb, x0, y1, dw, y2 - y1);
      return [x0, dw];
    };
    const lay = [FK.mk(1, 1), FK.mk(1, 1)], grk = FK.mk(1, 1);
    const front = sN => C(sN)[0] * sn + C(sN)[1] * cs > 0;
    // draw(g, sN, o): nose at sN m. o: portalS (columns beyond it are inside), opening (polygon, plate px: the inside
    // part shows only through it), dark (true | [r, g, b, a]: darken inside by depth over ramp = 5 m), cars = 5,
    // rock(car) -> m bob, grade(s) -> {mul: [r, g, b, a], add: [r, g, b, a]} per column, tint {c, a} outside,
    // zoomBlur {vp, eps, n = 6}.
    const draw = (g, sN, o = {}) => {
      const T = FK.need(S.id).el, portalS = o.portalS ?? 1e9, rock = o.rock || (() => 0);
      const [gin, gout] = lay.map(k => fresh(k, g)), rects = new Map([[gin, []], [gout, []]]),
        dk = o.dark === true ? [14, 10, 9, 0.88] : o.dark;
      const put = (ctx, xs, w, p0, p1, bob, s) => {
        const r = strip(ctx, T, xs, w, p0, p1, bob); if (!r) return;
        rects.get(ctx).push([r[0], r[1], s]);
        const d = dk ? cl((s - portalS) / (o.ramp ?? 5)) : 0;
        if (d > 0.01) {
          ctx.save(); ctx.globalCompositeOperation = 'source-atop';
          ctx.fillStyle = `rgba(${dk[0]},${dk[1]},${dk[2]},${dk[3] * d})`;
          ctx.fillRect(r[0] - 0.5, -3000, r[1] + 1, 7000); ctx.restore();
        }
      };
      const cars = cnt(o.cars, 5, 100);
      if (cols(F0, FC) + cols(FC, g1) + Math.max(0, cars - 1) * cols(g1, g2) > MAX_COLS) {
        throw new RangeError("rigid: step too small for column span");
      }
      for (const [xs, w, l] of sideCols(cars, ST).reverse()) { // far to near
        const car = Math.floor(l / LC), lw = LC * w / (xs < g1 ? g1 - FC : g2 - g1), s = sN + l;
        put(s > portalS ? gin : gout, xs, w, pos(sN, xs, l), pos(sN, xs + w, l + lw), rock(car), s);
      }
      if (front(sN)) for (let xs = F0; xs < FC; xs = advance(xs)) {
        const w = Math.min(ST, FC - xs);
        put(sN > portalS ? gin : gout, xs, w, pos(sN, xs), pos(sN, xs + w), rock(0), sN);
      }
      if (o.grade) for (const [ly, rs] of rects) for (const [key, op] of [['mul', 'multiply'], ['add', 'screen']]) {
        // column rects filled with the grade, cut to the vehicle's alpha, then blended
        const gr = fresh(grk, g); let any = false;
        for (const [x0, dw, s] of rs) {
          const q = o.grade(s)[key]; if (!q || q[3] < 0.005) continue; any = true;
          gr.fillStyle = key === 'mul' ? `rgb(${q.slice(0,
            3).map(c => 255 - q[3] * (255 - c)).join(',')})` : `rgba(${q.join(',')})`;
          gr.fillRect(x0 - 0.5, -3000, dw + 1, 7000);
        }
        if (!any) continue;
        gr.save(); gr.setTransform(1, 0, 0, 1, 0, 0); gr.globalCompositeOperation = 'destination-in';
        gr.drawImage(ly.canvas, 0, 0); gr.restore();
        ly.save(); ly.setTransform(1, 0, 0, 1, 0, 0); ly.globalCompositeOperation = op;
        ly.drawImage(gr.canvas, 0, 0); ly.restore();
      }
      g.save(); g.setTransform(1, 0, 0, 1, 0, 0); // inside part only through the opening, then the outside part
      if (o.opening) {
        g.save(); g.setTransform(gin.getTransform()); poly(g, o.opening); g.clip(); g.setTransform(1, 0, 0, 1, 0, 0);
        g.drawImage(gin.canvas, 0, 0); g.restore();
      } else g.drawImage(gin.canvas, 0, 0);
      if (o.tint) {
        gout.save(); gout.setTransform(1, 0, 0, 1, 0, 0); gout.globalCompositeOperation = 'source-atop';
        gout.globalAlpha = o.tint.a;
        gout.fillStyle = o.tint.c; gout.fillRect(0, 0, gout.canvas.width, gout.canvas.height); gout.restore();
      }
      // approach ~ zoom about the vanishing point: n scaled copies
      const zb = o.zoomBlur, zvp = zb && Array.isArray(zb.vp) ? zb.vp : [],
        n = zb && Number.isFinite(zb.eps) && zb.eps > 0.002 && Number.isFinite(zvp[0]) && Number.isFinite(zvp[1])
          ? cnt(zb.n, 6, 32) : 1;
      if (n > 1) {
        const v = gout.getTransform().transformPoint({ x: zvp[0], y: zvp[1] });
        for (let k = 0; k < n; k++) {
          const z = 1 + zb.eps * k / (n - 1); g.globalAlpha = 1 / (k + 1);
          g.setTransform(z, 0, 0, z, v.x * (1 - z), v.y * (1 - z));
          g.drawImage(gout.canvas, 0, 0);
        }
      } else g.drawImage(gout.canvas, 0, 0);
      g.restore();
    };
    const frontPt = (sN, xs, ys) => { const p = pos(sN, xs); return [p[0], Yof(S.rows(xs), ys), p[1]]; };
    return { h, phi, C, N, proj, LC, draw, frontPt, frontVisible: front };
  };
  FK.rigid = Object.assign(rigid, { lin, sm });
})();
