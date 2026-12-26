// film.js: dispatcher for val-eth-explainer (Ethereum validator keys, 75s, 854×480)
(() => {
  const F = window.FILM, W = 854, H = 480, K = window.KIT, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
  window.SCENES = window.SCENES || {};
  const idx = T => { let i = 0; F.shots.forEach((b, j) => { if (T >= b.s - 1e-9) i = j; }); return i; };
  function caption(g, sh, w, isFirst) {
    const lines = sh.cap.split('|'), px = 26;
    const pop = isFirst ? 1 : ob(cl(w / .18));
    const lineP = isFirst ? 1 : cl(w / .55);
    const y0 = H - 56 - (lines.length - 1) * 30;
    g.save();
    g.translate(W / 2, y0 + 18); g.scale(.94 + .06 * pop, .94 + .06 * pop); g.translate(-W / 2, -(y0 + 18));
    lines.forEach((s, k) => K.txt(g, s, W / 2, y0 + k * 30, px, K.C.ink));
    const ly = y0 + (lines.length - 1) * 30 + 18;
    K.line(g, 60, ly, W - 60, ly, 4, sh.tint || K.C.orange, lineP, 77);
    g.restore();
  }
  FK.shot({ id: 'film', assets: [], draw(g, T) {
    K.setT(T);
    const i = idx(T), sh = F.shots[i], w = T - sh.s;
    g.drawImage(K.bg(), 0, 0);
    if (F.end < F.dur - 1e-6 && T >= F.end - 1e-9) return;
    const punch = i === 0 ? 1 : 1 + .018 * (1 - e3(cl(w / .22)));
    // scenes are drawn for 412 px; shrink them to end above the caption (two lines start higher)
    const fit = window.FK_NO_CAPTION ? 1 : (sh.cap.includes('|') ? 372 : 396) / (H - 68);
    g.save();
    g.beginPath(); g.rect(0, 0, W, (H - 68) * fit); g.clip();
    g.translate(W / 2, 0); g.scale(fit, fit); g.translate(-W / 2, 0);
    g.translate(W / 2, (H - 68) / 2); g.scale(punch, punch); g.translate(-W / 2, -(H - 68) / 2);
    const sc = window.SCENES[sh.id];
    if (sc) sc(g, w, K, sh.e - sh.s);
    else K.txt(g, sh.id, W / 2, (H - 68) / 2, 80, K.C.ink);
    g.restore();
    K.setT(T); // forget the scene's light surfaces so the caption keeps its own ink
    if (!window.FK_NO_CAPTION) caption(g, sh, w, i === 0);
  } });
})();
