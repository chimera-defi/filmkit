// film.js: dispatcher for "Why 0.999… = 1". Exact time passed to each scene so audio hits align cleanly.
(() => {
  const F = window.FILM, W = 1080, H = 1350, K = window.KIT, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
  window.SCENES = window.SCENES || {};
  const idx = T => { let i = 0; F.shots.forEach((b, j) => { if (T >= b.s - 1e-9) i = j; }); return i; };

  function caption(g, sh, w, isFirst) {
    const swap = sh.cap2 !== undefined && w >= sh.cap2_at;
    const tw = swap ? w - sh.cap2_at : w;
    const lines = (swap ? sh.cap2 : sh.cap).split('|'), px = 76;
    const pop = isFirst ? 1 : ob(cl(tw / .18));
    const y0 = 1152 - (lines.length - 1) * 44;
    g.save();
    g.translate(W / 2, y0 + 36);
    g.scale(.94 + .06 * pop, .94 + .06 * pop);
    g.translate(-W / 2, -(y0 + 36));
    lines.forEach((s, k) => {
      g.font = `900 ${px}px Inter, sans-serif`;
      const mw = g.measureText(s).width;
      const sz = mw > 960 ? Math.floor(px * 960 / mw) : px;
      K.txt(g, s, W / 2, y0 + k * 92, sz, K.C.ink);
    });
    const ly = y0 + (lines.length - 1) * 92 + 30;
    K.line(g, 120, ly, 960, ly, 9, sh.tint || K.C.orange, isFirst && !swap ? 1 : cl(tw / .55), 77);
    g.restore();
  }

  FK.shot({
    id: 'film',
    assets: [],
    draw(g, T) {
      K.setT(T);
      const i = idx(T), sh = F.shots[i], w = T - sh.s;
      g.drawImage(K.bg(), 0, 0);
      if (T >= F.end - 1e-9) return;   // end card owns the last seconds
      const punch = i === 0 ? 1 : 1 + .025 * (1 - e3(cl(w / .2)));
      g.save();
      g.beginPath(); g.rect(0, 0, W, 1035); g.clip();
      g.translate(W / 2, 517); g.scale(punch, punch); g.translate(-W / 2, -517);
      const sc = window.SCENES[sh.id];
      if (sc) sc(g, w, K, sh.e - sh.s);
      else K.txt(g, sh.id, W / 2, 500, 140, K.C.ink);
      g.restore();
      caption(g, sh, w, i === 0);
    }
  });
})();
