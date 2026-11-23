// clipfx: a sleeping animal breathes inside a generated take, an ear flicks, a ring follows the ball by frame-index track.
FK.shot({
  id: 'take',
  assets: ['take'],
  draw(g, t, u, FK) {
    const P = FK.clip(g, 'take', t);                                     // cover-fit, scale 2 (640 -> 1280)
    FK.clipfx.breathe(g, 'take', P, [180, 200, 460, 322], t, { amp: 16, hz: 1.2, ym: 240 });
    FK.clipfx.breathe(g, 'take', P, [436, 190, 460, 222], t, { amp: -12, k: FK.clipfx.flick(t, 0.5), cw: 3 });  // ear flick
    const [x, y] = FK.clipfx.track([[0, 40, 120], [71, 608, 120]], P.n), [sx, sy] = P.pt(x, y);
    g.save(); g.strokeStyle = '#e8402a'; g.lineWidth = 4; g.beginPath(); g.arc(sx, sy, 34, 0, 7); g.stroke(); g.restore();
  },
});
