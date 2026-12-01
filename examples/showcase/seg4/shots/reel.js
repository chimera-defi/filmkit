// Shader reel: four glsl-studies materials, each opened by the stolen lantern's light as it tumbles through.
// Starts on a golden flash (the end of the action-anime shot) and ends on rain rings on a pond (into the real lake).
(() => {
  const TAU = Math.PI * 2;
  const S = [
    { s: FK.glsl('glsl/print_11_combed_marbling_bands.glsl'), z: 2.6, cx: .45, cy: .48, u: t => ({ uOpen: FK.clamp(t / 1.6) }) },
    { s: FK.glsl('glsl/minerals_01_agate_slice_with_bands_growing_inward_from_a_cavity.glsl'), z: 2.0, cx: .5, cy: .52 },
    { s: FK.glsl('glsl/leaves_02_japanese_maple.glsl'), z: 1.25, cx: .5, cy: .5 },
    { s: FK.glsl('glsl/liquids_14_rain_rings_on_a_pond.glsl'), z: 1.15, cx: .5, cy: .5 },
  ];
  const T0 = [0, 1.5, 3.0, 4.5];                       // each study's start; the next opens as a circle from the lantern
  const path = t => ({ x: FK.W * (.5 + .3 * Math.sin(t * 1.25 - 1.2)), y: FK.H * (.5 + .2 * Math.sin(t * 2.1)), r: t * 3.2 });
  function study(g, i, t, k) {
    const st = S[i], z = st.z * (1 + .05 * k), w = FK.W * z, h = FK.H * z;
    st.s.draw(g, t, { x: FK.W / 2 - w * st.cx, y: FK.H / 2 - h * st.cy, w, h, res: .75, u: st.u ? st.u(t) : {} });
  }
  function lantern(g, x, y, rot, s) {                   // the round orange paper lantern, drawn in code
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
    let i = 0; while (i < 3 && t >= T0[i + 1]) i++;
    study(g, i, t, (t - T0[i]) / 1.5);
    const p = path(t);
    if (i < 3) {                                          // the next study opens from the lantern over the last 0.45 s
      const o = FK.clamp((t - (T0[i + 1] - .45)) / .45);
      if (o > 0) { g.save(); g.beginPath(); g.arc(p.x, p.y, FK.ease.inOut(o) * FK.H * 1.15, 0, TAU); g.clip(); study(g, i + 1, t, 0); g.restore(); }
    }
    lantern(g, p.x, p.y, Math.sin(p.r) * .5 * (1 - FK.clamp((t - 4.5) / 1.2)), .9 - .25 * FK.clamp((t - 4.5) / 1.5));   // settles onto the pond, carried on into the next world
    const fl = 1 - FK.clamp(t / .45);                       // golden flash in from the previous shot
    if (fl > 0) { g.fillStyle = `rgba(255,214,140,${fl})`; g.fillRect(0, 0, FK.W, FK.H); }
    FK.vignette(g, .3);
  } });
})();
