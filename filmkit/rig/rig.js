// filmkit rig: pure-in-t character life (breath, blink, sway, combo, eyelid, cutout part). Needs core.js + engine.js.
(() => {
  const FK = window.FK, TAU = Math.PI * 2;
  const breath = (t, o = {}) => Math.sin(TAU * ((o.hz ?? 0.38) * t + (o.ph || 0))) * (o.amp ?? 0.007);
  const blink = (t, o = {}) => { // one blink per `every` seconds (jittered 0.75..1.25), close 25% / hold 20% / open 55%
    const { seed = 0, every = 4, dur = 0.2 } = o, first = o.first ?? 1 + FK.hash(0, seed) * every * 0.5;
    const k = Math.floor((t - first) / every);
    if (t < first || k < 0) return 0;
    const at = j => (t - (first + j * every + (FK.hash(j + 1, seed) - 0.5) * every * 0.5)) / dur; // jittered slot j
    const v = q => q < 0 || q > 1 ? 0 : q < 0.25 ? q / 0.25 : q < 0.45 ? 1 : 1 - (q - 0.45) / 0.55;
    return Math.max(v(at(k)), v(at(k + 1))); // an early-jittered next blink can fall inside slot k
  };
  const sway = (t, o = {}) => FK.clamp(FK.noise(t * (o.hz ?? 0.25) * 2, 0, o.seed || 0) * (o.amp ?? 1) * 1.6, -1, 1);
  const life = (t, o = {}) => ({ // px values at 1080p; the shot scales them
    chest: 3.5 * Math.sin(TAU * t / 2.6 + (o.seed || 0)), headDy: 4 * Math.sin(TAU * t / 2.6 + (o.seed || 0) - 0.7),
    headRot: 0.025 * sway(t, { hz: 0.18, seed: (o.seed || 0) + 5 }), sway: sway(t, { seed: o.seed }),
    blink: blink(t, o),
  });
  const lid = (g, o) => { // skin-coloured lid sliding down over an eye + a lash line; k = blink() 0..1
    const { x, y, rx, ry, k, skin = '#e8b894', ink = '#3a2a2a', rot = 0 } = o;
    if (k <= 0.02) return;
    g.save(); g.translate(x, y); g.rotate(rot);
    g.beginPath(); g.ellipse(0, 0, rx * 1.05, ry * 1.1, 0, 0, TAU); g.clip();
    g.fillStyle = skin; g.fillRect(-rx * 1.2, -ry * 1.2, rx * 2.4, ry * 2.4 * k);
    g.strokeStyle = ink; g.lineWidth = Math.max(1.2, ry * 0.25); g.lineCap = 'round';
    g.beginPath(); g.moveTo(-rx, -ry * 1.1 + ry * 2.2 * k); g.lineTo(rx, -ry * 1.1 + ry * 2.2 * k); g.stroke();
    g.restore();
  };
  // sprite `id` rotated about pivot [px, py] (layer coords); default draws it anchored at the pivot, or call fn(g)
  const part = (g, id, pivot, rot, fn, o = {}) => {
    g.save(); g.translate(pivot[0], pivot[1]); g.rotate(rot); g.translate(-pivot[0], -pivot[1]);
    if (fn) fn(g); else FK.sprite(g, id, pivot[0], pivot[1], o);
    g.restore();
  };
  FK.rig = { breath, blink, sway, life, lid, part };
})();
