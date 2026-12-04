// Shot C: psychedelic lantern (shader), then the warp calms and canvas-dissolves into the sharp anime lantern, which holds.
(() => {
  const W = FK.W, H = FK.H, S = FK.glsl('glsl/psy.glsl');
  const T_CALM = 1.9, T_DIS = 2.6, T_END = 3.0;           // shot seconds: calm begins, dissolve begins, anime lantern fully in (holds to 3.6)
  FK.shot({ id: 'psy', assets: ['lantern'], draw(g, t) {
    const calm = FK.ease.inOut(FK.clamp((t - T_CALM) / (T_DIS - T_CALM + .4)));
    const roll = (15 * Math.PI / 180) * FK.clamp(t / 3.0);           // slow 15 degree roll
    const hue = t * 2.4;                                              // hue cycles about 1.1 turns over the shot
    if (t < T_END) S.draw(g, t, { res: .75, u: { uHue: hue, uRoll: roll, uCalm: calm } });
    const a = FK.ease.inOut(FK.clamp((t - T_DIS) / (T_END - T_DIS)));
    if (a > 0) { g.save(); g.globalAlpha = a; FK.plate(g, 'lantern'); g.restore(); }
  } });
})();
