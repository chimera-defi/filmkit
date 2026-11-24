// paint-platform: the code-painted platform scene as three parallax layers (far / mid / fg, 2048x1152 RGBA) under a slow push and pan.
// Each layer is drawn 8 % oversized about the frame centre, so the pan never shows a layer edge; far is opaque, so mid and fg never reveal a hole.
FK.shot({
  id: 'platform',
  assets: ['far', 'mid', 'fg'],
  draw(g, t, u, FK) {
    const W = 1920, H = 1080, S = 1.08, p = FK.ease.inOut(FK.clamp(u));
    const cam = FK.camera(g, { x: FK.lerp(W / 2, W / 2 + 40, p), y: FK.lerp(H / 2, H / 2 - 10, p), zoom: FK.lerp(1, 1.09, p), t });
    const lay = id => g => { const im = FK.plate(g, id, { cover: S, free: true }); return im; };
    cam.layer(0.75, lay('far'));
    FK.haze(g, { y: H * 0.5, h: H * 0.2, a: 0.1, t });
    FK.motes(g, t, { n: 30, seed: 3, soft: true, rect: [0, 150, W, 600], vx: 6, vy: -3 });
    cam.layer(0.88, lay('mid'));
    FK.shafts(g, t, { n: 2, seed: 2, angle: 0.55, a: 0.04 });
    cam.layer(1.0, lay('fg'));
    FK.grade(g, [{ mode: 'soft-light', c: '#ffd9a8', a: 0.25 }]);
    FK.vignette(g, 0.3);
  },
});
