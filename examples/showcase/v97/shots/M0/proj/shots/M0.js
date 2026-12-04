// Shot M0 (2 s): the stage lamp lights; a cut-paper card on the ground folds shut and a black paper gull (FK.fold + FK.bird) springs out and flies away over the layers.
FK.shot({id: 'M0', assets: ['gull'], draw(g, t, u, FK) {
  const TH = window.THEATRE, W = FK.W;
  TH.back(g, t);
  if (!window.__card) { // a cream paper card with deckled edge and a printed lantern
    const c = FK.mk(300, 300), x = c.getContext('2d'); x.fillStyle = '#f6e3b0'; x.beginPath(); for (let i = 0; i < 80; i++) { const q = i / 20, s4 = Math.floor(q), f = q - s4, P = [[0, 0], [300, 0], [300, 300], [0, 300], [0, 0]]; x.lineTo(P[s4][0] + (P[s4 + 1][0] - P[s4][0]) * f + 3 * Math.sin(i * 7), P[s4][1] + (P[s4 + 1][1] - P[s4][1]) * f + 3 * Math.cos(i * 5)); }
    x.fill(); x.strokeStyle = 'rgba(160,90,30,.6)'; x.lineWidth = 6; x.strokeRect(22, 22, 256, 256);
    x.fillStyle = 'rgba(200,70,30,.85)'; x.beginPath(); x.ellipse(150, 150, 46, 58, 0, 0, 7); x.fill(); window.__card = c;
  }
  const cx = 540, cy = 1060, uu = FK.prog(t, 0.35, 1.2, 'inOut');
  const lit = FK.prog(t, 0, 0.4, 'out');
  g.save(); g.translate(TH.sway(t) * 0.7, 0);
  if (t < 1.25) FK.fold(g, cx, cy, uu, { src: window.__card, k: 1.2, cycle: 'gull', bs: 0.78, feet: 0, by: -10 });
  if (t >= 1.25) {
    const y0 = cy - 70, path = [[1.25, cx, y0], [1.5, cx + 90, y0 - 170], [1.75, cx + 230, y0 - 400], [2.1, cx + 520, y0 - 760], [2.4, cx + 800, y0 - 900]];
    const p = q => FK.spline(path, q);
    g.save(); g.filter = 'blur(7px)'; g.globalAlpha = 0.35; g.translate(14, 40); FK.bird(g, 'gull', t, p, { s: 0.78, fps: 12, tint: { c: '#5b2a06', a: 1, mode: 'source-atop' } }); g.restore();
    FK.bird(g, 'gull', t, p, { s: 0.78, fps: 12, rim: { dx: -1, dy: -1, k: 2, c: '#ffd890', a: 0.3 } });
  }
  g.restore();
  TH.front(g, t);
  if (lit < 1) { g.fillStyle = `rgba(20,8,2,${0.85 * (1 - lit)})`; g.fillRect(0, 0, W, FK.H); }
}});
