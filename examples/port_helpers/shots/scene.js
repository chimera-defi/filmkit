// Every flight / water / rigid / wheel helper once, over a plate whose track vanishes into a tunnel mouth.
let R;
FK.shot({
  id: 'scene',
  assets: ['scene', 'train', 'bird', 'bike', 'reed'],
  draw(g, t, u, FK) {
    const P = FK.plate(g, 'scene');
    g.save(); g.translate(P.x, P.y); g.scale(P.s, P.s);                  // plate px from here on
    // water: ring, crown, wake behind a boat point, a bird floating, glints
    FK.surf.glints(g, P, { x: 760, y: 420, w: 500, h: 280 }, t, { n: 24, size: 7 });
    FK.surf.ring(g, 1000, 560, 0.2, t, { r1: 90 });
    FK.surf.crown(g, 1120, 640, 0.9, t, { s: 1.6 });
    FK.surf.wake(g, tau => [800 + 120 * tau, 520 + 14 * Math.sin(tau * 3)], t, { w1: 70 });
    FK.surf.floater(g, 'bird', 1000, 450, t, { s: 0.7, frame: 1, alt: 2, wl: 50 });
    // the train: pinhole camera from the plate (horizon row, vanishing x, two rails at one row), columns pinned to 3D lines
    R = R || FK.rigid({ f: 1000, cx: 640, cy: 300, vpx: 900, rails: [549, 351, 620] }, { // built once: owns scratch canvases
      id: 'train', F0: 20, FC: 140, gap: [460, 640], carLen: 12, rows: () => ({ belt: 110, bb: 210, rail: 290 }),
    });
    const portalS = 60, OPEN = [[820, 340], [820, 272], [834, 262], [862, 262], [876, 272], [876, 340]];
    R.draw(g, FK.lerp(66, 4, u), {
      portalS, opening: OPEN, dark: true, cars: 3, zoomBlur: { vp: [900, 300], eps: 0.01, n: 5 },
      grade: s => ({ mul: [90, 100, 160, 0.3 * FK.clamp((s - 20) / 40)], add: [255, 210, 150, s < 14 ? 0.12 : 0] }),
    });
    // wheel: a cycle by distance with spokes over its wheels; a reed in the wind
    const dist = 260 * t, bx = 90 + dist % 1000;
    FK.cycle(g, 'bike', t, bx, 700, { s: 0.9, dist, shadow: { w: 150, h: 20, a: 0.4 } });
    FK.spokes(g, 'bike', t, bx, 700, { s: 0.9, rps: 3 });
    FK.warp(g, 'reed', 1200, 710, t, { s: 1.6, amp: 14, speed: 0.8 });
    // flight: a bird along a path, dust at the bike's start, scraps thrown
    FK.bird(g, 'bird', t, [[0, -60, 140], [1, 400, 80], [2, 900, 170], [3, 1400, 90]], { s: 0.9, tint: { c: '#6070a0', a: 0.2 } });
    FK.dust(g, 120, 700, 0.1, t, { r1: 50, a: 0.7 });
    FK.scraps(g, 300, 560, 0.3, t, { size: 14 });
    g.restore();
  },
});
