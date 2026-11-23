// filmkit helper (opt-in: "helpers": ["vehicle"]): a rigid painted vehicle (3/4-front sprite) on a measured straight
// track in true perspective (recipes/rigid-vehicle.md). V = FK.vehicle.make(cam, {sprite, SP, carLen, gauge,
// halfWidth});
// cam: {f, cx, cy (horizon row), vpx (track vanishing x), rails: [[xNear, xFar, y]]}. V.draw(g, sNose, o),
// V.lamps(g, sNose, a, o), V.frontPt. The sprite is cut into 5 px columns, each pinned to a 3D line and redrawn there.
(() => {
  const FK = window.FK;
  const SP = { // sprite measurements in sprite px (default: the cut 10 train sprite, 1360 x 974)
    F0: 30, FC: 505, GAP: [838, 1118], TAIL: 1355, front: { belt: 575, bb: 765, rail: 952 },
    belt: x => 579 + 0.036 * (x - 510), bb: x => 751 - 0.0973 * (x - 510),
    railPts: [[505, 905], [570, 906], [720, 858], [900, 805], [1020, 780], [1140, 752], [1260, 740], [1360, 724]],
    lamps: [[212, 222, 1.25], [85, 640, 1], [350, 640, 1]], // [x, y, relative size]
  };
  const lin = (pts, x) => {
    let i = 0; while (i < pts.length - 2 && x > pts[i + 1][0]) i++;
    const a = pts[i], b = pts[i + 1];
    return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]);
  };
  const sm = (a, b, x) => { const k = FK.clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
  const poly = (g, pts) => {
    g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
  };
  const clear = (x, w, h) => { x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, w, h); };
  const make = (cam, mo = {}) => {
    const S = { ...SP, ...mo.SP }, id = mo.sprite || 'vehicle_front';
    // sprite anchors at column xs: the front values blend into the side values round the curved corner (xs 460..540)
    const anchors = xs => {
      const k = sm(460, 540, xs), F = S.front;
      return { belt: F.belt + (S.belt(xs) - F.belt) * k, bb: F.bb + (S.bb(xs) - F.bb) * k,
        rail: F.rail + (lin(S.railPts, xs) - F.rail) * k };
    };
    const { f, cx, cy, vpx } = cam, phi = Math.atan2(vpx - cx, f), sn = Math.sin(phi), cs = Math.cos(phi);
    const [xn, xf, yr] = cam.rails[0], dy = yr - cy;
    const h = (mo.gauge ?? 1.435) * dy / ((xn - xf) * cs); // camera height above the rail head, from the gauge
    const C0 = [((xn + xf) / 2 - cx) * h / dy, f * h / dy];
    const C = s => [C0[0] + s * sn, C0[1] + s * cs], N = [cs, -sn]; // N: unit normal toward the camera side
    const proj = (X, Y, Z) => [cx + f * X / Z, cy + f * (h - Y) / Z];
    const W2 = mo.halfWidth ?? 1.3, LC = mo.carLen ?? cam.carLen ?? 12;
    // one column -> [X, Z] of its 3D vertical line; l undefined = front face (across the nose), else metres behind it
    const colPos = (sN, xs, l) => {
      if (l === undefined) {
        const lam = -W2 + 2 * W2 * (xs - S.F0) / (S.FC - S.F0), c = C(sN);
        return [c[0] + lam * N[0], c[1] + lam * N[1]];
      }
      const c = C(sN + l); return [c[0] + W2 * N[0], c[1] + W2 * N[1]];
    };
    // side columns as [xs, w, l]: car 1, then (cars - 1) repeats of car 2
    const sideCols = (cars, step) => {
      const out = [], [g1, g2] = S.GAP;
      for (let xs = S.FC; xs < g1; xs += step) out.push([xs, Math.min(step, g1 - xs), LC * (xs - S.FC) / (g1 - S.FC)]);
      for (let c = 1; c < cars; c++) {
        for (let xs = g1; xs < g2; xs += step) {
          out.push([xs, Math.min(step, g2 - xs), LC * (c + (xs - g1) / (g2 - g1))]);
        }
      }
      return out;
    };
    const lPer = (w, xs) => LC * w / (xs < S.GAP[0] ? S.GAP[0] - S.FC : S.GAP[1] - S.GAP[0]);
    const Yof = (a, ys) => (ys <= a.bb ? 1 + (a.bb - ys) / (a.bb - a.belt) : 1 - (ys - a.bb) / (a.rail - a.bb));
    // one sprite column strip [xs, xs + w] whose two edges sit at 3D points p0, p1; bob = vertical offset in metres
    const strip = (g, T, xs, w, p0, p1, bob) => {
      if (p0[1] < (mo.minZ ?? 0.6) || p1[1] < (mo.minZ ?? 0.6)) return null;
      const a = anchors(xs + w / 2), xa = cx + f * p0[0] / p0[1], xb = cx + f * p1[0] / p1[1], Zm = (p0[1] + p1[1]) / 2;
      const sy = Y => cy + f * (h - Y - bob) / Zm, x0 = Math.min(xa, xb), dw = Math.abs(xb - xa) + 0.7;
      const y0 = sy(Yof(a, 0)), y1 = sy(Yof(a, a.bb)), y2 = sy(Yof(a, T.naturalHeight));
      g.drawImage(T, xs, 0, w, a.bb, x0, y0, dw, y1 - y0 + 0.4);
      g.drawImage(T, xs, a.bb, w, T.naturalHeight - a.bb, x0, y1, dw, y2 - y1);
      return [x0, dw];
    };
    let lay = null, grk = null; // scratch canvases (inside / outside layers, grade), resized to the target
    const layer = g => {
      const c = g.canvas;
      if (!lay || lay[0].width !== c.width || lay[0].height !== c.height) {
        lay = [0, 1].map(() => FK.mk(c.width, c.height));
      }
      return lay.map(k => {
        const x = k.getContext('2d'); clear(x, k.width, k.height);
        x.setTransform(g.getTransform()); x.imageSmoothingQuality = 'high'; return x;
      });
    };
    const grc = g => {
      const c = g.canvas; if (!grk || grk.width !== c.width || grk.height !== c.height) grk = FK.mk(c.width, c.height);
      const x = grk.getContext('2d'); clear(x, grk.width, grk.height); x.globalCompositeOperation = 'source-over';
      x.setTransform(g.getTransform()); return x;
    };
    const V = {
      h, phi, C, N, proj, LC, SP: S,
      frontPt(sN, xs, ys) { // world point of a sprite pixel (front face only): for lamps
        const a = anchors(xs), p = colPos(sN, xs); return [p[0], Yof(a, ys), p[1]];
      },
      frontVisible(sN) { const c = C(sN); return c[0] * sn + c[1] * cs > 0; },
      // g already transformed to plate px. o: {sprite, step=5, cars=5, portalS (nose distance of the portal), opening
      // (plate polygon the inside part is clipped to), dark (inside part darkens), darkC=[14, 10, 9], darkA=.88,
      // darkRamp=5
      // rock(car) -> m, grade(s) -> {mul: [r,g,b,a], add: [r,g,b,a]}, tint {c, a}, zoomBlur {vp, eps, n=6}, alpha}
      draw(g, sN, o = {}) {
        const T = FK.img(o.sprite || id).el, step = o.step || 5, portalS = o.portalS ?? 1e9, cars = o.cars || 5;
        const rock = o.rock || (() => 0), [gin, gout] = layer(g), cols = sideCols(cars, step).reverse(); // far to near
        const dark = s => (o.dark ? FK.clamp((s - portalS) / (o.darkRamp ?? 5)) : 0), dc = o.darkC || [14, 10, 9];
        const rects = new Map([[gin, []], [gout, []]]);
        const put = (ctx, xs, w, p0, p1, bob, s) => {
          const r = strip(ctx, T, xs, w, p0, p1, bob); if (!r) return;
          rects.get(ctx).push([r[0], r[1], s]);
          const d = dark(s);
          if (d > 0.01) {
            ctx.save(); ctx.globalCompositeOperation = 'source-atop';
            ctx.fillStyle = `rgba(${dc},${(o.darkA ?? 0.88) * d})`;
            ctx.fillRect(r[0] - 0.5, -3000, r[1] + 1, 7000); ctx.restore();
          }
        };
        for (const [xs, w, l] of cols) {
          const s = sN + l, car = Math.floor(l / LC), p0 = colPos(sN, xs, l), p1 = colPos(sN, xs + w, l + lPer(w, xs));
          put(s > portalS ? gin : gout, xs, w, p0, p1, rock(car), s);
        }
        if (V.frontVisible(sN)) {
          for (let xs = S.F0; xs < S.FC; xs += step) {
            const w = Math.min(step, S.FC - xs);
            put(sN > portalS ? gin : gout, xs, w, colPos(sN, xs), colPos(sN, xs + w), rock(0), sN);
          }
        }
        // light by position: column rects filled with the grade, cut to the vehicle's alpha, multiplied, screened on
        if (o.grade) {
          for (const [ly, rs] of rects) {
            for (const [key, op] of [['mul', 'multiply'], ['add', 'screen']]) {
              const gr = grc(g); let any = false;
              for (const [x0, dw, s] of rs) {
                const q = o.grade(s)[key]; if (!q || q[3] < 0.005) continue;
                any = true;
                gr.fillStyle = key === 'mul' ? `rgb(${q.slice(0, 3).map(c => 255 - q[3] * (255 - c)).join(',')})`
                  : `rgba(${q[0]},${q[1]},${q[2]},${q[3]})`;
                gr.fillRect(x0 - 0.5, -3000, dw + 1, 7000);
              }
              if (!any) continue;
              gr.save(); gr.setTransform(1, 0, 0, 1, 0, 0); gr.globalCompositeOperation = 'destination-in';
              gr.drawImage(ly.canvas, 0, 0); gr.restore();
              ly.save(); ly.setTransform(1, 0, 0, 1, 0, 0); ly.globalCompositeOperation = op;
              ly.drawImage(gr.canvas, 0, 0); ly.restore();
            }
          }
        }
        // composite: the part inside only through the opening, then the part outside
        g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
        if (o.opening) {
          g.save(); g.setTransform(gin.getTransform()); poly(g, o.opening); g.clip();
          g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(gin.canvas, 0, 0); g.restore();
        } else g.drawImage(gin.canvas, 0, 0);
        if (o.tint) {
          gout.save(); gout.setTransform(1, 0, 0, 1, 0, 0); gout.globalCompositeOperation = 'source-atop';
          gout.globalAlpha = o.tint.a; gout.fillStyle = o.tint.c;
          gout.fillRect(0, 0, gout.canvas.width, gout.canvas.height);
          gout.restore();
        }
        // motion blur: the approach is close to a zoom about the vanishing point, so the outside layer is averaged over
        // n copies scaled about it by up to (1 + eps)
        const zb = o.zoomBlur, n = zb && zb.eps > 0.002 ? zb.n || 6 : 1;
        if (n > 1) {
          const v = gout.getTransform().transformPoint({ x: zb.vp[0], y: zb.vp[1] });
          for (let k = 0; k < n; k++) {
            const z = 1 + zb.eps * k / (n - 1); g.globalAlpha = 1 / (k + 1);
            g.setTransform(z, 0, 0, z, v.x * (1 - z), v.y * (1 - z)); g.drawImage(gout.canvas, 0, 0);
          }
        } else { g.globalAlpha = o.alpha ?? 1; g.drawImage(gout.canvas, 0, 0); }
        g.restore();
      },
      // headlamp glows (lighter blend), a = strength. o: {size=1, bob, opening + portalS (clip while inside),
      // c=[[255,236,190],[255,214,140],[255,190,110]] (centre, mid, edge rgb)}
      lamps(g, sN, a, o = {}) {
        if (!V.frontVisible(sN)) return;
        const [c0, c1, c2] = o.c || [[255, 236, 190], [255, 214, 140], [255, 190, 110]];
        for (const [xs, ys, k] of S.lamps) {
          const [X, Y, Z] = V.frontPt(sN, xs, ys), [x, y] = proj(X, Y + (o.bob || 0), Z);
          const r = f * 0.55 * k / Z * (o.size || 1);
          g.save(); g.globalCompositeOperation = 'lighter';
          if (o.opening && sN > o.portalS) { poly(g, o.opening); g.clip(); }
          const gr = g.createRadialGradient(x, y, 0, x, y, r * 2.4);
          gr.addColorStop(0, `rgba(${c0},${0.9 * a})`); gr.addColorStop(0.18, `rgba(${c1},${0.45 * a})`);
          gr.addColorStop(1, `rgba(${c2},0)`);
          g.fillStyle = gr; g.beginPath(); g.arc(x, y, r * 2.4, 0, 7); g.fill(); g.restore();
        }
      },
    };
    return V;
  };
  FK.vehicle = { SP, make };
})();
