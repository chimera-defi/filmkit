// A lantern at frame centre reveals the valley as its warm radius grows.
(() => {
  const S = FK.glsl('glsl/valley.glsl');
  FK.shot({ id: 'valley', assets: [], draw(g, t, u) {
    S.draw(g, t, { res: 1, u: { uR: 0.04 + 0.53 * FK.ease.inOut(FK.clamp(u)) } });
  } });
})();
