// filmkit canvas fx: water ripple, blurred (group blur). Pure in t, drawn in the layer.
(() => {
  const FK = window.FK, TAU = Math.PI * 2;
  FK.water = (g, P, r, t, o = {}) => { // strips of the plate region (its blur copies when P.blur) shifted by sines
    const { amp = 2, rowH = 3, speed = 0.4, freq = 0.09, nearBoost = 1.2 } = o, pa = g.globalAlpha;
    if (typeof rowH !== 'number' || !Number.isFinite(rowH) || rowH <= 0) throw new Error('water rowH must be a finite number > 0: ' + rowH);
    const [lo, hi, m] = P.blur ? FK.blurPick(P.id, P.blur) : [P.el || FK.need(P.id).el, null, 0];
    g.save(); g.beginPath(); g.rect(P.x + r.x * P.s, P.y + r.y * P.s, r.w * P.s, r.h * P.s); g.clip();
    for (const [im, al] of [[lo, 1], [hi, m]]) {
      if (al < 0.01) continue;
      g.globalAlpha = pa * al;
      for (let j = 0; j < r.h; j += rowH) {
        const y = r.y + j, ph = TAU * (y * freq - t * speed), k = j / r.h;
        const dx = amp * (0.4 + nearBoost * k) * (Math.sin(ph) + 0.5 * Math.sin(ph * 2.3 + 1.7 + t * 2));
        g.drawImage(im, r.x, y, r.w, rowH, P.x + (r.x + dx) * P.s, P.y + y * P.s, r.w * P.s, rowH * P.s + 0.6);
      }
    }
    g.restore();
  };
  let tmp; // draw anything blurred (a sprite group, a clipped shape): fn(ctx) draws under g's transform; px in layer px
  FK.blurred = (g, px, fn) => {
    if (px < 0.4) { g.save(); try { fn(g); } finally { g.restore(); } return; }
    const { width: cw, height: ch } = g.canvas;
    if (!tmp || tmp.width !== cw || tmp.height !== ch) tmp = FK.mk(cw, ch);
    const x = tmp.getContext('2d'), m = g.getTransform();
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, tmp.width, tmp.height); x.setTransform(m);
    x.save(); try { fn(x); } finally { x.restore(); } // no state leaks to the next call or frame
    g.save(); try { g.setTransform(1, 0, 0, 1, 0, 0); g.filter = `blur(${px * Math.hypot(m.a, m.b)}px)`;
      g.drawImage(tmp, 0, 0); } finally { g.restore(); }
  };
  // cast shadow from a sprite's own alpha silhouette: FK.castShadow(g, id, x, y, {s, rot, flip, frame, squash .3, skew 0, blur 4, a .45, c})
  // (x, y) = where the sprite's anchor touches the ground; the silhouette is flattened onto the ground (squash), sheared (skew = sun
  // direction), blurred, multiplied. Alpha-aware: the shadow has the leaf's lobes, nothing outside them.
  FK.castShadow = (g, id, x, y, o = {}) => {
    const a = FK.need(id), f = o.frame || 0, base = a.frames ? a.frames[f] : a.el, w = base.naturalWidth, h = base.naturalHeight;
    const ax = o.ax ?? (o.fx != null ? o.fx * w : a.m.ax ?? (a.m.fx ?? 0.5) * w), ay = o.ay ?? (o.fy != null ? o.fy * h : a.m.ay ?? (a.m.fy ?? 1) * h), sil = FK.tinted(id + '#sil' + f, base, o.c || '#1c1422', 1, 'source-atop');
    g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = o.a ?? 0.45;
    FK.blurred(g, o.blur ?? 4, c => {
      c.translate(x, y); c.transform(1, 0, o.skew || 0, o.squash ?? 0.3, 0, 0); if (o.rot) c.rotate(o.rot);
      c.scale((o.flip ? -1 : 1) * (o.sx ?? o.s ?? 1), o.sy ?? o.s ?? 1); c.drawImage(sil, -ax, -ay);
    });
    g.restore();
  };
})();
