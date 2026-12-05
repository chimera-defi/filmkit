(() => { const S = FK.glsl('glsl/sky.glsl');
  FK.shot({ id: 'sky', assets: [], draw(g, t) { S.draw(g, t, { res: 1 }); } }); })();
