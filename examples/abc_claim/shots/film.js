// film.js: dispatcher for the abc film. One shot, 24 scenes (window.SCENES[id](g, t, K)), a big caption on from frame 0, a punch + flash on every cut.
// Scene contract: draw only inside y 0..1020 (the caption owns 1060-1250); t = seconds since the scene started; no Math.random, no Date; pure in t.
(() => {
  const F = window.FILM, W = 1080, H = 1350, K = window.KIT, FKx = FK, cl = FK.clamp, lerp = FK.lerp, pr = FK.prog, ob = FK.ease.outBack, e3 = FK.ease.out3;
  window.SCENES = window.SCENES || {};
  const idx = T => { let i = 0; F.shots.forEach((b, j) => { if (T >= b.s - 1e-9) i = j; }); return i; };
  function caption(g, sh, w) { // big whole caption, two lines at most, shown whole from frame 0 (pops in, never typed)
    const lines = sh.cap.split('|'), px = 84, pop = ob(cl(w / .18)), y0 = 1130 - (lines.length - 1) * 50;
    g.save(); g.translate(W / 2, y0 + 40); g.scale(.92 + .08 * pop, .92 + .08 * pop); g.translate(-W / 2, -(y0 + 40));
    lines.forEach((s, k) => { const y = y0 + k * 100; g.font = `900 ${px}px Inter, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
      g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 0; g.shadowOffsetX = 4; g.shadowOffsetY = 6; g.fillStyle = '#f4f1ea'; g.fillText(s, W / 2, y); g.shadowColor = 'transparent'; });
    g.restore(); }
  FK.shot({ id: 'film', assets: [], draw(g, T) {
    K.setT(T); const i = idx(T), sh = F.shots[i], w = T - sh.s;
    g.drawImage(K.bg(), 0, 0);
    if (T >= F.end - 1e-9) return;   // end card owns the last seconds on a clean panel
    const punch = 1 + .045 * (1 - e3(cl(w / .22)));        // each cut lands with a small zoom-out
    g.save(); g.beginPath(); g.rect(0, 0, W, 1040); g.clip(); g.translate(W / 2, 520); g.scale(punch, punch); g.translate(-W / 2, -520);
    const sc = window.SCENES[sh.id]; if (sc) sc(g, w, K); else { K.txt(g, sh.id, W / 2, 500, 160, K.C.white); }
    g.restore();
    caption(g, sh, w);
    const fl = 1 - cl(w / .08); if (fl > 0 && i > 0) { g.save(); g.globalAlpha = .12 * fl; g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H); g.restore(); }
  } });
})();
