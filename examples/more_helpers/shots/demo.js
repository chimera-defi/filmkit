// Calls the second helper set once (wheel, flight, particles, splash): warp, cycle, spokes, bird, dust, scraps, motes(soft), glints, splashes.*, ease.anticipate, e, lerpLog.
FK.shot({
  id: 'demo',
  assets: ['scene', 'reed', 'bird'],
  draw(g, t, u, FK) {
    const P = FK.plate(g, 'scene');
    FK.water(g, P, { x: 0, y: 360, w: 1280, h: 360 }, t, { amp: 3, nearBoost: 2 });
    FK.glints(g, P, { x: 0, y: 380, w: 1280, h: 330 }, t, { n: 30, size: 8 });
    const sway = FK.warp(g, 'reed', 200, 360, t, { s: 1.4, amp: 14, speed: 0.6 });
    const [hx, hy] = sway.at(30, 20); g.fillStyle = '#e04848'; g.beginPath(); g.arc(hx, hy, 8, 0, 7); g.fill();
    FK.cycle(g, 'bird', t, 420, 200, { s: 1.2, face: 'left' });
    FK.spokes(g, 'bird', t, 420, 330, { s: 1.2, color: '#222', lw: 2 });
    FK.bird(g, 'bird', t, [[0, 100, 120], [1.5, 700, 70], [3, 1200, 160]], { s: 0.9 });
    const k = FK.e('out', t / 3), z = FK.lerpLog(1, 4, k), lean = FK.ease.anticipate(FK.clamp(t / 2));
    g.fillStyle = '#2b2a55'; g.fillRect(40, 40, 20 * z, 14); g.fillRect(40, 60, 100 * lean, 10);
    FK.dust(g, 640, 600, 0.6, t, { r1: 60 });
    FK.scraps(g, 900, 300, 0.5, t, { size: 22 });
    FK.motes(g, t, { soft: true, n: 25, size: [6, 14] });
    const S = FK.splashes;
    S.ring(g, 800, 520, 0.4, t); S.crown(g, 1000, 560, 0.5, t, { s: 1.6 });
    S.wake(g, tau => [500 + tau * 300, 640], t, { t0: 0, t1: 3 });
    S.floater(g, 'bird', 300, 560, t, { s: 0.8, frame: 1, alt: 2, wl: 50 });
  },
});
