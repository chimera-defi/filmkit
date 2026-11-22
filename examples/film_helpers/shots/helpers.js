// Uses every look/rail/fold/face/blur helper once. Logical canvas 1280x720; the plate is 1600x900, so plate px * 0.8.
FK.shot({
  id: 'helpers',
  assets: ['scene', 'kid', 'card', 'bird'],
  draw(g, t, u, FK) {
    const blur = 24 * FK.prog(t, 0, 3, 'inOut');                       // rack focus: the plate goes 0 -> 24 px soft
    const P = FK.plate(g, 'scene', { blur }), pt = (x, y) => P.pt(x, y);
    FK.blurred(g, 5, c => { for (const [x, r] of [[180, 40], [420, 55], [880, 48]]) { // a sprite group blurred live
      c.fillStyle = '#4d7a58'; c.beginPath(); c.arc(...pt(x, 590), r * P.s * 1.6, 0, 7); c.fill();
    } });
    FK.haze(g, { y: pt(0, 560)[1], h: 90, c: '#fff0dc', a: 0.3, t });
    FK.dapple(g, t, [0, pt(0, 780)[1], 700, 260], { seed: 2, a: 0.28, sz: 80 });
    // the train rides the rail by arc length and is clipped at the tunnel mouth, so it never draws through the stone
    const R = FK.rail([[-500, 735], [400, 722], [800, 714], [1180, 706], [1600, 696]].map(p => pt(...p)));
    const half = 200 * P.s, d = FK.lerp(half - 120, R.len - half + 700 * P.s, FK.prog(t, 0, 3, 'inOut'));
    const T = R.place(d, half);
    g.save(); g.beginPath(); g.rect(0, 0, pt(1180, 0)[0], FK.H); g.clip();
    g.translate(T.x, T.y); g.rotate(T.a);
    g.fillStyle = '#c0504a'; g.fillRect(-half, -78 * P.s, 2 * half, 78 * P.s);
    g.fillStyle = '#ffe9b0';
    for (let i = 0; i < 6; i++) g.fillRect(-half + (14 + i * 66) * P.s, -62 * P.s, 40 * P.s, 28 * P.s);
    g.restore();
    // the kid: form shadow from the preset light, then face edits in sprite pixels over the same transform
    const [kx, ky] = pt(300, 850), s = 1.05, so = { s, shadow: { w: 130, h: 26, a: 0.45 } };
    const r = FK.formShade(g, 'kid', kx, ky, so, FK.LIGHT.day), el = FK.A.kid.el, sad = FK.prog(t, 0.4, 1.6, 'inOut');
    g.save(); g.translate(kx, ky); g.scale(s, s); g.translate(-r.ax, -r.ay);
    FK.face.patch(g, [[52, 61], [88, 61], [90, 82], [50, 82]], FK.face.skin(el, 48, 70, 2), Math.min(1, sad * 3));
    if (sad > 0) FK.face.mouth(g, 70, 72, 24, -0.9 * sad, { w: 3.5, col: FK.face.ink(el, 30, 40, 80, 30) });
    FK.face.brow(g, 48, 44 - 3 * sad, 18, { k: sad * 3, w: 3, col: FK.face.ink(el, 30, 4, 80, 30) });
    FK.face.tear(g, [[56, 64], [55, 76], [57, 90]], FK.prog(t, 1.2, 2.4), 4);
    g.restore();
    // the card folds into a paper bird with a seal baked on every frame (lazy, once), then flaps
    FK.bakeCycle('bird', 'bird_seal', (c, i, w, h) => {
      c.fillStyle = '#e04848'; c.beginPath(); c.arc(w * 0.5, h * 0.55 + (i - 1) * -6, 7, 0, 7); c.fill();
    });
    const [cx, cy] = pt(760, 820);
    FK.fold(g, cx, cy, FK.prog(t, 0.2, 2.2), { src: FK.A.card.el, k: 0.8, cycle: 'bird_seal', bs: 2.4, t, by: 40 });
    FK.shafts(g, t, { n: 3, seed: 1, rect: [0, 0, FK.W, FK.H * 0.85], a: 0.11 });
    FK.vignette(g, 0.3);
  },
});
