// film.js: dispatcher for Math Short B ("Every whole number above 1 is made of primes").
// One shot, 6 scenes: window.SCENES[id](g, t, K, dur). Frame 0 is always a complete hero frame.
(() => {
  const F = window.FILM, W = 1080, H = 1350, K = window.KIT, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
  window.SCENES = window.SCENES || {};
  const idx = T => { let i = 0; F.shots.forEach((b, j) => { if (T >= b.s - 1e-9) i = j; }); return i; };
  function caption(g, sh, w, isFirst) {
    const lines = sh.cap.split('|'), px = 80;
    const pop = isFirst ? 1 : ob(cl(w / .18));
    const lineP = isFirst ? 1 : cl(w / .55);
    const y0 = 1135 - (lines.length - 1) * 48;
    g.save();
    g.translate(W / 2, y0 + 38); g.scale(.94 + .06 * pop, .94 + .06 * pop); g.translate(-W / 2, -(y0 + 38));
    lines.forEach((s, k) => K.txt(g, s, W / 2, y0 + k * 96, px, K.C.ink));
    const ly = y0 + (lines.length - 1) * 96 + 30;
    K.line(g, 130, ly, 950, ly, 9, sh.tint || K.C.orange, lineP, 77);
    g.restore();
  }
  FK.shot({ id: 'film', assets: [], draw(g, T) {
    K.setT(T);
    const i = idx(T), sh = F.shots[i], w = T - sh.s;
    g.drawImage(K.bg(), 0, 0);
    if (T >= F.end - 1e-9) return;   // standard FilmKit end card owns the last 5 seconds
    const punch = i === 0 ? 1 : 1 + .025 * (1 - e3(cl(w / .22)));
    g.save();
    g.beginPath(); g.rect(0, 0, W, 1030); g.clip();
    g.translate(W / 2, 515); g.scale(punch, punch); g.translate(-W / 2, -515);
    const sc = window.SCENES[sh.id];
    if (sc) sc(g, w, K, sh.e - sh.s);
    else K.txt(g, sh.id, W / 2, 500, 160, K.C.ink);
    g.restore();
    caption(g, sh, w, i === 0);
  } });
})();
