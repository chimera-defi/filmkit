// MAPFOLD part 2 (0.9 s): the flat map card (last frame of part 1) shrinks onto a paper table, FK.fold shuts it,
// a paper gull springs out and flies east, toward the storm.
FK.shot({
  id: 'fold',
  assets: ['card', 'gull'],
  draw(g, t, u, FK) {
    const W = FK.W, H = FK.H, cx = W / 2, cy = H * 0.52;
    const k = FK.lerp(1, 0.66, FK.ease.inOut(FK.clamp(t / 0.2)));              // card settles from full frame to a card on the table
    const sh = FK.clamp(t / 0.2);
    g.fillStyle = '#F6E6B4'; g.fillRect(0, 0, W, H);                          // butter paper table, same family as the map
    const bg = g.createRadialGradient(cx, cy, 80, cx, cy, 900); bg.addColorStop(0, 'rgba(255,248,214,.9)'); bg.addColorStop(1, 'rgba(214,176,92,.35)');
    g.fillStyle = bg; g.fillRect(0, 0, W, H);
    const f = FK.clamp((t - 0.17) / 0.4), tf = 0.58;                           // fold progress; the gull flies from tf
    if (t < tf) {
      FK.fold(g, cx, cy, f, { src: FK.A.card.el, k, cycle: 'gull', bs: 1.5, t, by: 0, feet: 0, step: true, sha: 0.3 * sh, shc: '#6b4a14' });
    } else {
      const d = t - tf, e = FK.ease.in(FK.clamp(d / 0.34)), x0 = cx, y0 = cy;
      const path = q => { const r = Math.max(0, q - tf); return [x0 + r * 620 + r * r * 360, y0 - r * 220 - r * r * 700 + Math.sin(r * 14) * 6]; };
      const s = FK.lerp(1.5, 1.2, FK.clamp(d / 0.34));
      FK.bird(g, 'gull', t, path, { s, fps: 12, bob: 0, bank: 0.5, dir: 'right' });
    }
    FK.vignette(g, 0.16);
  },
});
