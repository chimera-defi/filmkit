// inception_city: a 10 s unhinged folding-city demo drawn in code through the opt-in "inception" helper.
// The fold algebra and city credit Inception-City (MIT); see NOTICE.md. Frame 0 already carries the full title.
(() => {
  const clamp = FK.clamp, ease = FK.ease.inOut;
  const pulse = t => {
    const x = t - 7.15;
    if (x <= 0) return 0;
    const k = clamp(x / 0.38), env = k * k * (3 - 2 * k);
    return Math.sin(x * 4.2) * Math.exp(-x * 1.2) * env;
  };
  const folds = t => {
    const main = 0.62 + 2.35 * ease(clamp(t / 5.6)) + 0.09 * Math.sin(t * 3.7) + 0.16 * pulse(t);
    const far = 0.18 + 1.55 * ease(clamp((t - 0.8) / 6.4)) - 0.10 * pulse(t) + 0.07 * Math.sin(t * 2.9 + 1.2);
    const side = ease(clamp((t - 1.0) / 5.0));
    const left = 0.12 + 1.32 * side + 0.09 * pulse(t) + 0.06 * Math.sin(t * 4.3 + 0.5);
    const right = -(0.10 + 1.16 * ease(clamp((t - 1.7) / 5.2)) + 0.11 * pulse(t) + 0.05 * Math.sin(t * 3.4 + 2.1));
    return [
      { hx: 0, hz: 252, nx: 0, nz: 1, angle: far, radius: 58 },
      { hx: 0, hz: 126, nx: 0, nz: 1, angle: main, radius: 64 },
      { hx: -126, hz: 0, nx: -1, nz: 0, angle: left, radius: 44 },
      { hx: 126, hz: 0, nx: 1, nz: 0, angle: right, radius: 50 },
    ];
  };
  const cam = t => {
    const e = ease(clamp(t / 8.8)), p = pulse(t);
    return {
      pos: [Math.sin(t * 0.65) * 9, 45 + 31 * e, -150 + 68 * e],
      target: [Math.sin(t * 0.4 + 0.8) * 10, 34 + 70 * e, 105 + 30 * e],
      fov: 52 + 4 * e,
      roll: 0.05 * Math.sin(t * 1.7) + 0.2 * p,
    };
  };
  FK.shot({ id: 'city', assets: [], draw(g, t, u) {
    FK.inception.city(g, t, { seed: 527, folds, cam: cam(t), look: 'dusk', creases: true });
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 34; i++) {
      const h = FK.hash(i, 527), h2 = FK.hash(i, 528), h3 = FK.hash(i, 529);
      const x = ((h * FK.W + t * (18 + h2 * 46)) % FK.W + FK.W) % FK.W;
      const y = ((h2 * FK.H - t * (24 + h3 * 58)) % FK.H + FK.H) % FK.H;
      const r = 1.2 + h3 * 2.8, a = 0.18 + 0.45 * h * (0.6 + 0.4 * Math.sin(t * 2.4 + i));
      g.fillStyle = i % 3 ? `rgba(255,196,128,${a.toFixed(3)})` : `rgba(120,255,238,${a.toFixed(3)})`;
      g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    }
    g.restore();
    FK.vignette(g, 0.42);
    g.save();
    g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    g.fillStyle = 'rgba(9,8,22,.55)'; g.fillRect(48, 52, 6, 98);
    g.fillStyle = 'rgba(120,255,238,.9)'; g.fillRect(48, 52, 6, 34);
    g.font = '900 76px "DejaVu Sans", Arial, sans-serif';
    g.lineWidth = 7; g.strokeStyle = 'rgba(8,8,20,.55)'; g.strokeText('INCEPTION CITY', 72, 114);
    g.fillStyle = 'rgba(255,246,228,.97)'; g.fillText('INCEPTION CITY', 72, 114);
    g.font = '600 38px "DejaVu Sans", Arial, sans-serif';
    g.lineWidth = 5; g.strokeStyle = 'rgba(8,8,20,.55)';     g.strokeText('a folding dream, flattened in code', 74, 166);
    g.fillStyle = 'rgba(255,214,178,.92)'; g.fillText('a folding dream, flattened in code', 74, 166);
    g.textAlign = 'right'; g.font = '700 38px "DejaVu Sans Mono", monospace';
    g.lineWidth = 4; g.strokeStyle = 'rgba(8,8,20,.55)'; g.strokeText('DREAM LVL 1 · ×20', FK.W - 44, 76);
    g.fillStyle = 'rgba(140,255,240,.85)'; g.fillText('DREAM LVL 1 · ×20', FK.W - 44, 76);
    g.font = '500 38px "DejaVu Sans", Arial, sans-serif';
    g.strokeText('Fold: Inception-City (MIT) · filmkit helper', FK.W - 44, FK.H - 34);
    g.fillStyle = 'rgba(242,238,228,.78)';
    g.fillText('Fold: Inception-City (MIT) · filmkit helper', FK.W - 44, FK.H - 34);
    g.restore();
  } });
})();
