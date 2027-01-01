// film.js: dispatcher for the abc series. One shot, N scenes: window.SCENES[id](g, t, K, dur). Caption in ink, underlined by a pen stroke; a small punch on each cut.
(() => {
  const F = window.FILM, W = 1080, H = 1350, K = window.KIT, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
  window.SCENES = window.SCENES || {};
  const idx = T => { let i = 0; F.shots.forEach((b, j) => { if (T >= b.s - 1e-9) i = j; }); return i; };
  function caption(g, sh, w) {
    const lines = sh.cap.split('|'), pop = ob(cl(w / .18)), y0 = 1130 - (lines.length - 1) * 50;
    const px = Math.min(84, ...lines.map(s => { g.font = '900 84px Inter, sans-serif'; const m = g.measureText(s).width; return m > 960 ? 84 * 960 / m : 84; }));
    g.save(); g.translate(W / 2, y0 + 40); g.scale(.94 + .06 * pop, .94 + .06 * pop); g.translate(-W / 2, -(y0 + 40));
    lines.forEach((s, k) => K.txt(g, s, W / 2, y0 + k * 100, px, K.C.ink));
    const ly = y0 + (lines.length - 1) * 100 + 30; K.line(g, 130, ly, 950, ly + 4, 9, sh.tint || K.C.orange, cl(w / .7), 77, { amp: 3 });
    g.restore(); }
  FK.shot({ id: 'film', assets: [], draw(g, T) {
    K.setT(T); const i = idx(T), sh = F.shots[i], w = T - sh.s;
    g.drawImage(K.bg(), 0, 0);
    if (T >= F.end - 1e-9) return;   // end card owns the last seconds on a clean panel
    const punch = 1 + .03 * (1 - e3(cl(w / .22)));
    g.save(); g.beginPath(); g.rect(0, 0, W, 1040); g.clip(); g.translate(W / 2, 520); g.scale(punch, punch); g.translate(-W / 2, -520);
    const sc = window.SCENES[sh.id]; if (sc) sc(g, w + (i === 0 ? 1.2 : .5), K, sh.e - sh.s); else K.txt(g, sh.id, W / 2, 500, 160, K.C.ink);
    g.restore(); caption(g, sh, w);
  } });
})();
