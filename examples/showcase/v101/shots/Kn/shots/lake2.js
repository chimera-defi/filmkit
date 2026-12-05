// Shot K_c: ember flare opens a dusk lake lit by the lantern: caustics, ripples, rain rings, refraction, volumetric glow, aurora, bloom, push-in, bobbing lantern.
(() => {
  const TAU = Math.PI * 2, W = FK.W, H = FK.H, S = FK.glsl('glsl/lake2.glsl');
  const DUR = 5.5, FLARE = 0.8, LY = -0.141;
  const lay = FK.mk(W, H), lg = lay.getContext('2d'), ln = FK.mk(500, 500), lng = ln.getContext('2d');
  const bl = FK.mk(W / 6, H / 6), bg = bl.getContext('2d');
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
  FK.shot({ id: 'lake2', assets: ['kbl', 'c3b'], draw(g, t) {
    const E = FK.ease.inOut, open = E(FK.clamp((t - .3) / 2.6)), rain = 1 - E(FK.clamp((t - .6) / 3.4)) * .85;
    const lit = FK.clamp((t - .2) / .9), tail = FK.clamp((t - (DUR - .6)) / .6), te = E(tail), calm = 1 - te;
    // lantern drifts and bobs on the water (settles to the plate position in the dissolve)
    const dx = (.032 * Math.sin(t * .85 + .4) + .012 * Math.sin(t * 2.1)) * W * calm;
    const ly = LY + (.0045 * Math.sin(t * 2.3) + .0025 * Math.sin(t * 3.7 + 1)) * calm;
    const rot = (.06 * Math.sin(t * 1.5) + .03 * Math.sin(t * 2.9)) * calm;
    const cx = W / 2 + dx, cy = H / 2 - ly * H;
    S.draw(lg, t, { res: .75, u: { uC: [dx / H, ly], uOpen: open, uRain: rain, uDolly: 1.7 * t, uLit: (.55 + .45 * lit) * (.96 + .04 * Math.sin(t * 9)), uTail: te } });
    // reflection of the lantern body in the water: mirrored strips, shifted by ripples, fading with depth
    lng.clearRect(0, 0, 500, 500); lantern(lng, 250, 250, 0, 1, 0);
    const k = 1.5 * (1 - .45 * te), base = cy + 84 * k;
    for (let y = 0; y < 190; y += 3) {
      const wob = Math.sin(y * .11 + t * 3.1) * (3 + y * .09) * k + Math.sin(y * .047 - t * 1.7) * 2;
      const f = y / 190, a = .12 * (1 - f) * (1 - f) * (.5 + .5 * lit);
      lg.save(); lg.globalAlpha = a; lg.globalCompositeOperation = 'screen';
      const sy = 250 + 84 - y / k * .75;                                   // mirrored source row
      lg.drawImage(ln, 0, sy, 500, 3, cx - 250 * k + wob, base + y * 1.0, 500 * k, 3.2); lg.restore();
    }
    { lg.save(); lg.globalCompositeOperation='lighter'; const gl=lg.createRadialGradient(cx,cy,0,cx,cy,260*k); gl.addColorStop(0,'rgba(255,190,90,.55)'); gl.addColorStop(1,'rgba(255,120,30,0)'); lg.fillStyle=gl; lg.beginPath(); lg.arc(cx,cy,260*k,0,TAU); lg.fill(); lg.restore(); }
    // composite with push-in
    const push = 1 + .13 * E(FK.clamp((t - .4) / 4.2)) * (1 - te);
    g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
    g.save(); g.translate(W / 2, H * .46); g.scale(push, push); g.translate(-W / 2, -H * .46); g.drawImage(lay, 0, 0, W, H); g.restore();
    // bloom: bright parts blurred back over the frame
    bg.clearRect(0, 0, bl.width, bl.height); bg.filter = 'brightness(.75) contrast(1.9)'; bg.drawImage(g.canvas, 0, 0, bl.width, bl.height); bg.filter = 'none';
    g.save(); g.globalCompositeOperation = 'screen'; g.filter = 'blur(16px)'; g.globalAlpha = .22; g.drawImage(bl, 0, 0, W, H); g.restore();
    if (tail > 0) { g.save(); g.globalAlpha = te; g.drawImage(FK.A.kbl.el, 0, 0, W, H); g.restore(); }
    if (t < FLARE + .7) {
      const a = t < FLARE ? 1 : 1 - E((t - FLARE) / .7);
      g.save(); g.globalAlpha = a; FK.clip(g, 'c3b', Math.min(t, FLARE - .001), { rate: 24 }); g.restore();
    }
  } });
})();
