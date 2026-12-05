// Shot I: the world as dots the ember can still light. Wind strips them away until one ring (the lantern) is left over a faint glow.
// Dots come from `filmkit image dots` (iso90.txt, 90 rows); the wind front and the ring are canvas clip paths around FK.ascii draw calls.
(() => {
  const W = FK.W, H = FK.H, TAU = Math.PI * 2, A = FK.ascii('iso90.txt');
  const txt = (() => { const r = new XMLHttpRequest(); r.open('GET', '/iso90.txt', false); r.send(); return r.responseText; })();
  const rows = txt.replace(/\n+$/, '').split('\n'), cols = Math.max(...rows.map(r => r.length)), nr = rows.length;
  const pitch = Math.min(W / (cols + 1), H / ((nr + 1) * 1.8));
  const ox = (W - cols * pitch) / 2, oy = (H - nr * pitch * 1.8) / 2;
  const SRC_W = 856, SRC_H = 1072, RC_S = [520, 575], RING_S = 215, RING_T = 36;      // ring centre, radius, thickness in the 856x1072 still
  const kx = cols * pitch / SRC_W, ky = nr * pitch * 1.8 / SRC_H;
  const RC = [ox + RC_S[0] * kx, oy + RC_S[1] * ky], RING = RING_S * kx, RT = RING_T * kx;
  const S0 = 1.12;                                                              // map scale so the ring centre can sit at frame centre
  const lay = document.createElement('canvas'); lay.width = W; lay.height = H; const lg = lay.getContext('2d');
  const view = (g, s) => { g.translate(W / 2, H / 2); g.scale(s, s); g.translate(-RC[0], -RC[1]); };
  FK.shot({ id: 'dots', assets: [], draw(g, t) {
    const push = 1 + .08 * FK.ease.inOut(FK.clamp(t / 3)), s = S0 * push, T = FK.prog(t, .55, 2.25, 'inOut');
    g.fillStyle = 'rgb(11,8,10)'; g.fillRect(0, 0, W, H);
    // faint orange glow of the ember, rising as the dots go
    const gr = RING * s * 1.35, pulse = .9 + .1 * Math.sin(t * 9) * Math.sin(t * 5.3);
    const gl = g.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, gr);
    const ga = (.16 + .2 * T) * pulse; gl.addColorStop(0, `rgba(255,140,50,${ga})`); gl.addColorStop(.7, `rgba(210,80,20,${ga * .45})`); gl.addColorStop(1, 'rgba(150,40,10,0)');
    g.fillStyle = gl; g.fillRect(0, 0, W, H);
    // wind front: ragged, left to right; dots left of it are gone
    const F = y => -420 + (W + 900) * T + 150 * FK.noise(y * .006, t * .8, 3) + 60 * FK.noise(y * .02, t * 2, 5);
    const side = (x0) => { g.beginPath(); g.moveTo(x0, 0); for (let y = 0; y <= H; y += 15) g.lineTo(F(y) + (x0 === 0 ? 0 : x0), y); };
    const dotsAlive = (a) => { g.save(); g.beginPath(); g.moveTo(W + 400, -20); for (let y = -20; y <= H + 20; y += 15) g.lineTo(F(y), y); g.lineTo(W + 400, H + 20); g.closePath(); g.clip();
      view(g, s); A.draw(g, t, { u: 1, loop: 4, alpha: a }); g.restore(); };
    const ghost = (off, a, back, wd) => { g.save(); g.beginPath(); for (let y = -20; y <= H + 20; y += 15) g.lineTo(F(y) - wd, y);
      for (let y = H + 20; y >= -20; y -= 15) g.lineTo(F(y), y); g.closePath(); g.clip();
      view(g, s); g.translate(off, -off * .12); A.draw(g, t, { u: 1, loop: 4, alpha: a }); g.restore(); };
    const ember = .86 + .1 * Math.sin(t * 7);                                // the world, lit only by the ember
    if (T < 1) { dotsAlive(ember); if (T > 0) { ghost(150 / s, ember * .4, 0, 200); ghost(320 / s, ember * .2, 0, 330); } }
    // the ring: dots on an annulus around the lantern, tinted gold; it is never stripped
    lg.clearRect(0, 0, W, H); lg.save(); lg.beginPath(); lg.arc(W / 2, H / 2, (RING + RT / 2) * s, 0, TAU);
    lg.arc(W / 2, H / 2, (RING - RT / 2) * s, 0, TAU, true); lg.clip(); lg.save(); view(lg, s); A.draw(lg, t, { u: 1, loop: 4 }); lg.restore();
    lg.globalCompositeOperation = 'source-atop'; const tg = lg.createRadialGradient(W / 2, H / 2, RING * s * .7, W / 2, H / 2, RING * s * 1.1);
    tg.addColorStop(0, '#ffe9a8'); tg.addColorStop(1, '#ff9a3a'); lg.fillStyle = tg; lg.fillRect(0, 0, W, H); lg.restore();
    g.save(); g.globalAlpha = .9 + .1 * Math.sin(t * 11); g.drawImage(lay, 0, 0); g.restore();
    FK.vignette(g, .45);
  } });
})();
