// photo.js: one shot. Every photo as a full-frame card in order, title follows the photo count.
(() => {
  const D = window.SD, W = D.W, H = D.H, P = D.photos, N = P.length;
  const clamp = FK.clamp, lerp = FK.lerp;
  const text = (g, s, x, y, px, o = {}) => { g.font = `${o.it ? 'italic ' : ''}900 ${px}px Inter, sans-serif`; g.textAlign = o.al || 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = o.col || '#fff'; g.fillText(s, x, y); };
  FK.shot({ id: 'main', assets: P.map(p => p.art), draw(g, T) {
    let k = 0; for (let i = 0; i < N; i++) if (P[i].t <= T) k = i;
    const p = P[k], u = clamp((T - p.t) / p.d), im = FK.A[p.art].el;
    const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height;
    const z = 1 + .04 * u, cover = Math.max(W / iw, H / ih), fit = Math.min(W / iw, H / ih);
    const draw = s => g.drawImage(im, W / 2 - iw * s / 2, H / 2 - ih * s / 2, iw * s, ih * s);
    g.fillStyle = '#efe6d2'; g.fillRect(0, 0, W, H);
    // a photo near 4:5 fills the frame; any other shape shows whole over a blurred copy of itself, so nobody is cropped out
    if (fit / cover > .9) draw(cover * z);
    else { g.save(); g.filter = 'blur(36px) brightness(.55)'; draw(cover * 1.1); g.restore(); draw(fit * z / 1.04); }
    const top = g.createLinearGradient(0, 0, 0, H * .28); top.addColorStop(0, 'rgba(15,12,10,.62)'); top.addColorStop(1, 'rgba(15,12,10,0)');
    g.fillStyle = top; g.fillRect(0, 0, W, H * .28);
    const M = 64, FS = W * .082;
    if (T < 1.8) { text(g, D.title, M, M + FS * 1.0, FS * 1.18); text(g, 'ONE TRIP', M, M + FS * 2.15, FS * 1.18, { col: '#ff5a1f' }); }
    const px = FS * 1.5, tot = '/' + N;
    g.save(); g.translate(W - M, M + px * .95);
    g.font = `900 ${px * .55}px Inter`; const tw = g.measureText(tot).width;
    text(g, tot, 0, 0, px * .55, { al: 'right', col: 'rgba(255,255,255,.6)' });
    text(g, String(k + 1), -tw, 0, px, { al: 'right', col: '#ff5a1f' }); g.restore();
  } });
})();
