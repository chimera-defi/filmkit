// Pond shot: exercises every canvas feature. Logical canvas 1280x720; the ground plate is 1600x900, so plate px * 0.8.
FK.shot({
  id: 'pond',
  assets: ['sky', 'clouds', 'hills_far', 'hills_mid', 'hills_near', 'ground', 'reed', 'body', 'head'],
  draw(g, t, u, FK) {
    const p = FK.prog(t, 0, 2.6, 'inOut3');                      // push in + pan right
    const cam = FK.camera(g, { x: FK.lerp(640, 740, p), y: FK.lerp(360, 350, p), zoom: FK.lerp(1, 1.22, p), t });
    const warm = { c: '#ffd9a0', a: 0.25 };
    cam.layer(0.08, g => {                                       // sky plate + drifting clip, far away
      FK.plate(g, 'sky');
      g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = 0.45; FK.clip(g, 'clouds', t); g.restore();
      FK.motes(g, t, { n: 26, seed: 4, rect: [0, 60, 1280, 220], vx: 10, vy: -5 });
    });
    cam.layer(0.22, g => FK.sprite(g, 'hills_far', 640, 420, { tint: { c: '#c8d4ee', a: 0.2 } }));
    cam.layer(0.38, g => FK.sprite(g, 'hills_mid', 640, 462, { flip: true }));
    cam.layer(0.5, g => FK.sprite(g, 'hills_near', 640, 505, { tint: { c: '#9fb8c8', a: 0.15 } }));
    cam.layer(0.7, g => {                                        // ground plate: pond, reeds, character glued to it
      const P = FK.plate(g, 'ground');
      FK.water(g, P, { x: 360, y: 660, w: 880, h: 190 }, t, { amp: 3, speed: 0.5 });
      FK.splash(g, ...P.pt(780, 750), FK.at('splash'), t, { r: 120, seed: 2, drops: 14 });
      [[420, 650], [465, 665], [1270, 700], [1235, 690], [300, 860]].forEach(([x, y], i) => {
        const [rx, ry] = P.pt(x, y), rot = 0.08 * FK.rig.sway(t, { seed: i, hz: 0.5 });
        FK.sprite(g, 'reed', rx, ry, { s: 0.8 + 0.1 * (i % 3), rot, tint: warm });
      });
      const life = FK.rig.life(t, { seed: 3 }), blink = FK.rig.blink(t, { seed: 3, first: 0.7, every: 1.6 });
      const [bx, by] = P.pt(300, 730), s = 0.95, sw = FK.rig.sway(t, { seed: 3 });
      const body = FK.sprite(g, 'body', bx, by, { sx: s, sy: s * (1 + 3 * FK.rig.breath(t)), rot: 0.03 * sw, tint: warm,
        shadow: { w: 190, h: 34, a: 0.5 } });
      const nx = bx + 0.03 * sw * -(296 * s), ny = by - (296 - 48) * s * (1 + 3 * FK.rig.breath(t)) + life.headDy * 0.4;
      FK.rig.part(g, 'head', [nx, ny], life.headRot + 0.04 * sw, g => {
        FK.sprite(g, 'head', nx, ny, { s, tint: warm });
        for (const ex of [50, 90]) {
          FK.rig.lid(g, { x: nx + (ex - 70) * s, y: ny - 50 * s, rx: 9 * s, ry: 11 * s, k: blink, skin: '#f2caa8' });
        }
      });
    });
    cam.layer(1.0, g => {                                        // foreground: reeds + falling petals
      const dark = { c: '#2f4a3a', a: 0.45 }, r = sd => 0.06 * FK.rig.sway(t, { seed: sd });
      FK.sprite(g, 'reed', 120, 760, { s: 1.5, rot: r(9), tint: dark });
      FK.sprite(g, 'reed', 1190, 770, { s: 1.7, flip: true, rot: r(11), tint: dark });
      FK.petals(g, t, { n: 22, seed: 5, rect: [-100, -80, 1500, 900], fall: 70, wind: 60 });
    });
    FK.grade(g, [{ mode: 'soft-light', c: '#ffd9a8', a: 0.35 }, { mode: 'multiply', c: '#f3efff', a: 0.5 }]);
    FK.vignette(g, 0.35);
  },
});
