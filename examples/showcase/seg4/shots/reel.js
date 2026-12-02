// The lantern's flight, as a world built by its own light (shader-skills scene `glsl/world.scene.glsl`).
// Enters on the golden flash that ends the action-anime shot; ends on the lantern afloat on a lake, which the next seam wipes to the real lake.
(() => {
  const TAU = Math.PI * 2, W = FK.W, H = FK.H, S = FK.glsl('glsl/world.glsl');
  const DUR = 6, TOUCH = 4.7, WATER_Y = -0.20;
  // lantern in frame units (height = 1, origin centre, y up): a swing across the sky, a dive, then a settle on the water
  const lant = t => {
    const a = FK.clamp(t / TOUCH), e = FK.ease.inOut(a);
    const x = .30 * Math.sin(a * 3.4 + .6) * (1 - a) ;
    const y = .26 - .46 * Math.pow(a, 1.6) + .06 * Math.sin(a * 9) * (1 - a);   // down to the water line
    return t < TOUCH ? { x, y: Math.max(y, WATER_Y) } : { x: 0, y: WATER_Y + .012 * Math.sin((t - TOUCH) * 3) * Math.exp(-(t - TOUCH) * 1.4) };
  };
  function lantern(g, x, y, rot, s) {                   // the round orange paper lantern, drawn in code (same as the earlier shots)
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
    g.globalCompositeOperation = 'lighter';
    const gl = g.createRadialGradient(0, 0, 0, 0, 0, 260); gl.addColorStop(0, 'rgba(255,190,90,.55)'); gl.addColorStop(1, 'rgba(255,120,30,0)');
    g.fillStyle = gl; g.beginPath(); g.arc(0, 0, 260, 0, TAU); g.fill(); g.globalCompositeOperation = 'source-over';
    const b = g.createRadialGradient(-20, -25, 10, 0, 0, 95); b.addColorStop(0, '#fff1b8'); b.addColorStop(.45, '#ffa23a'); b.addColorStop(1, '#c4471a');
    g.fillStyle = b; g.beginPath(); g.ellipse(0, 0, 92, 84, 0, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(150,50,10,.55)'; g.lineWidth = 3;
    for (let j = -3; j <= 3; j++) { g.beginPath(); g.ellipse(0, 0, 92 * Math.cos(j * .4), 84, 0, 0, TAU); g.stroke(); }
    g.fillStyle = '#3a2418'; g.fillRect(-34, -92, 68, 14); g.fillRect(-30, 80, 60, 12);
    g.strokeStyle = '#3a2418'; g.lineWidth = 5; g.beginPath(); g.arc(0, -100, 30, Math.PI, 0); g.stroke();
    g.restore();
  }
  FK.shot({ id: 'reel', assets: [], draw(g, t) {
    const p = lant(t), R = .10 + .90 * FK.ease.inOut(FK.clamp((t - .3) / 4.4));
    S.draw(g, t, { res: .75, u: { uC: [p.x, p.y], uR: R, uTouch: t < TOUCH ? -1 : t - TOUCH } });
    const px = W / 2 + p.x * H, py = H / 2 - p.y * H;
    const k = .78 - .30 * FK.clamp(t / TOUCH);          // it shrinks as it falls away from camera
    lantern(g, px, py, Math.sin(t * 2.2) * .35 * (1 - FK.clamp(t / TOUCH)), k);
    const wk = FK.clamp((t - (TOUCH - .6)) / .6);          // its reflection comes up as it meets the water
    if (wk > 0) { g.save(); g.globalAlpha = .38 * wk; g.translate(0, py + 2 * 92 * k + 8); g.scale(1, -1); g.translate(0, -py); lantern(g, px, py, 0, k * .95); g.restore(); }
    const fl = 1 - FK.clamp(t / .45);                       // golden flash in from the previous shot
    if (fl > 0) { g.fillStyle = `rgba(255,214,140,${fl})`; g.fillRect(0, 0, W, H); }
    FK.vignette(g, .3);
  } });
})();
