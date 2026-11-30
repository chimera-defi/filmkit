// glsl_study: one glsl-studies shader as a whole shot. The study renders the frame; uOpen sweeps 0 -> 1 so the combed bands
// travel; a slow push-in comes from drawing the shader larger than the frame. Credit line at the bottom (MIT, glsl/NOTICE.md).
(() => {
  const S = FK.glsl('glsl/print_11_combed_marbling_bands.glsl');
  FK.shot({ id: 'marbling', assets: [], draw(g, t, u) {
    const e = FK.ease.inOut(FK.clamp(u)), z = 1 + 0.08 * e, w = FK.W * z, h = FK.H * z;
    S.draw(g, t, { x: (FK.W - w) / 2, y: (FK.H - h) / 2, w, h, u: { uOpen: e } });
    FK.vignette(g, 0.35);
    g.font = '28px Georgia, serif'; g.fillStyle = 'rgba(245,238,220,.85)'; g.textAlign = 'right';
    g.fillText('Shader: "Combed marbling bands", glsl-studies (MIT)', FK.W - 48, FK.H - 44);
  } });
})();
