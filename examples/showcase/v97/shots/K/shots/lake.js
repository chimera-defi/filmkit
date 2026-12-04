// Shot K: ember flare (last 0.8 s of the c3b take) opens a calm dusk lake; dissolves to the real lake photo (r5a) in the last 0.6 s.
(() => {
  const TAU = Math.PI * 2, W = FK.W, H = FK.H, S = FK.glsl('glsl/lake.glsl');
  const DUR = 5.5, FLARE = 0.8, LY = -0.141;       // lantern frame y (units of H, up): lines up with the lantern in r5a
  function lantern(g, x, y, rot, s, glow) {
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
    g.globalCompositeOperation = 'lighter';
    const gl = g.createRadialGradient(0, 0, 0, 0, 0, 260); gl.addColorStop(0, `rgba(255,190,90,${.5 * glow})`); gl.addColorStop(1, 'rgba(255,120,30,0)');
    g.fillStyle = gl; g.beginPath(); g.arc(0, 0, 260, 0, TAU); g.fill(); g.globalCompositeOperation = 'source-over';
    const b = g.createRadialGradient(-20, -25, 10, 0, 0, 95); b.addColorStop(0, '#fff1b8'); b.addColorStop(.45, '#ffa23a'); b.addColorStop(1, '#c4471a');
    g.fillStyle = b; g.beginPath(); g.ellipse(0, 0, 92, 84, 0, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(150,50,10,.55)'; g.lineWidth = 3;
    for (let j = -3; j <= 3; j++) { g.beginPath(); g.ellipse(0, 0, 92 * Math.cos(j * .4), 84, 0, 0, TAU); g.stroke(); }
    g.fillStyle = '#3a2418'; g.fillRect(-34, -92, 68, 14); g.fillRect(-30, 80, 60, 12);
    g.strokeStyle = '#3a2418'; g.lineWidth = 5; g.beginPath(); g.arc(0, -100, 30, Math.PI, 0); g.stroke();
    g.restore();
  }
  FK.shot({ id: 'lake', assets: ['r5a', 'c3b'], draw(g, t) {
    const open = FK.ease.inOut(FK.clamp((t - .3) / 2.6));
    const rain = 1 - FK.ease.inOut(FK.clamp((t - .6) / 3.4)) * .92;
    const lit = FK.clamp((t - .2) / .9);
    const ly = LY + .004 * Math.sin(t * 1.7) + .002 * Math.sin(t * 2.9);
    S.draw(g, t, { res: .75, u: { uC: [0, ly], uOpen: open, uRain: rain, uDolly: .9 * t, uLit: .55 + .45 * lit } });
    const tail = FK.clamp((t - (DUR - .6)) / .6), px = W / 2, py = H / 2 - ly * H;
    const k = (1.5 + .06 * t / DUR) * (1 - .45 * FK.ease.inOut(tail));   // ~330 px tall; eases toward photo size in the dissolve
    lantern(g, px, py, Math.sin(t * 1.3) * .03, k, 1);
    if (tail > 0) { g.save(); g.globalAlpha = FK.ease.inOut(tail); FK.plate(g, 'r5a', {}); g.restore(); }
    if (t < FLARE + .7) {
      const a = t < FLARE ? 1 : 1 - FK.ease.inOut((t - FLARE) / .7);
      g.save(); g.globalAlpha = a; FK.clip(g, 'c3b', Math.min(t, FLARE - .001), { rate: 24 }); g.restore();
    }
  } });
})();
