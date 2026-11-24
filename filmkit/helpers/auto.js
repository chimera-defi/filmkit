// filmkit helper auto (needs helpers particles + look): FK.auto(spec) registers one shot from a plan.json shot
// ({id, camera, subject, props, fg, fx, light, clip}). Art missing from manifest.json is drawn as a placeholder.
// Layers by depth .35 plate, .6 mist, 1 subject, 1.5 foreground (parallax 1 : 2 : 4). Pure in t.
(() => {
  const FK = window.FK;
  let man;
  const manifest = () => { // read once, synchronously: which art exists decides the shot's assets
    if (!man) {
      try {
        const x = new XMLHttpRequest(); x.open('GET', '/manifest.json', false); x.send();
        man = JSON.parse(x.responseText);
      }
      catch (e) { man = {}; }
    }
    return man;
  };
  const MOVES = { // camera at eased progress e: [x offset, y offset, zoom] in logical px / zoom; a = camera.amount
    push: (e, a) => [0, 0, 1 + 0.12 * a * e], pull: (e, a) => [0, 0, 1 + 0.12 * a * (1 - e)],
    'pan-left': (e, a) => [-160 * a * (2 * e - 1), 0, 1],
    'pan-right': (e, a) => [160 * a * (2 * e - 1), 0, 1],
    rise: (e, a) => [0, -120 * a * e, 1], drift: (e, a) => [40 * a * (2 * e - 1), 0, 1 + 0.04 * a * e],
  };
  const MAXPAN = { 'pan-left': [160, 0], 'pan-right': [160, 0], rise: [0, 120], drift: [40, 0] }; // [x, y] px x amount
  const GRADE = { day: [{ mode: 'soft-light', c: '#ffd9a0', a: 0.3 }],
    dusk: [{ mode: 'multiply', c: '#ffb878', a: 0.4 }] };
  const SKY = { day: ['#bcd8ea', '#f3e6c8'], dusk: ['#5d4a7a', '#f0a070'] };
  const HILL = { day: ['#9db78b', '#6f9a6a', '#4f7d55'], dusk: ['#7a5a78', '#5a3f66', '#3a2c4f'] };

  function placeholderPlate(g, light, seed) { // sky gradient + 3 noise hills, wider than the frame (camera moves)
    const W = FK.W, H = FK.H, sk = g.createLinearGradient(0, 0, 0, H * 0.75);
    sk.addColorStop(0, SKY[light][0]); sk.addColorStop(1, SKY[light][1]);
    g.fillStyle = sk; g.fillRect(-W * 0.5, -H * 0.5, W * 2, H * 2);
    HILL[light].forEach((c, i) => {
      g.fillStyle = c; g.beginPath(); g.moveTo(-W * 0.5, H * 1.5);
      for (let x = -W * 0.5; x <= W * 1.5; x += 40) {
        g.lineTo(x, H * (0.5 + 0.12 * i) + 70 * FK.noise(x * 0.002, i * 3, seed));
      }
      g.lineTo(W * 1.5, H * 1.5); g.fill();
    });
  }
  function placeholderSubject(g, x, y, h) { // soft ellipse standing on (x, y)
    const r = h / 2, gr = g.createRadialGradient(x, y - r, 0, x, y - r, r);
    gr.addColorStop(0, 'rgba(60,40,40,.85)'); gr.addColorStop(1, 'rgba(60,40,40,0)');
    g.save(); g.translate(x, y - r); g.scale(0.5, 1); g.translate(-x, -(y - r)); g.fillStyle = gr;
    g.beginPath(); g.arc(x, y - r, r, 0, 7); g.fill(); g.restore();
  }

  FK.auto = spec => {
    const m = manifest(), has = k => !!(m.images || {})[spec.id + k], light = spec.light || 'day';
    const hasClip = !!(m.clips || {})[spec.id + '_clip'], fxs = spec.fx || [];
    const seed = [...spec.id].reduce((a, ch) => a + ch.charCodeAt(0), 1);
    const props = (spec.props || []).filter(p => has('_' + p.name));   // extra keyed sprites, art/<id>_<name>.png
    const assets = ['_plate', '_subj', '_fg'].concat(props.map(p => '_' + p.name)).filter(has).map(k => spec.id + k)
      .concat(hasClip ? [spec.id + '_clip'] : []);
    const c = spec.camera || { move: 'push', amount: 1 }, a = c.amount ?? 1, mv = MOVES[c.move] || MOVES.push;
    FK.shot({ id: spec.id, assets, draw(g, t, u) {
      const W = FK.W, H = FK.H, e = FK.ease.inOut3(FK.clamp(u)), [ox, oy, zoom] = mv(e, a);
      const [px, py] = (MAXPAN[c.move] || [0, 0]).map(v => v * a), cx = W / 2 + ox, cy = H / 2 + oy;
      const cover = 1.04 + 2 * 0.35 * Math.max(px / W, py / H); // CANVAS.md Gotchas: no edge at depth .35
      const cam = FK.camera(g, { x: cx, y: cy, zoom, t });
      cam.layer(0.35, g => {
        if (hasClip) FK.clip(g, spec.id + '_clip', t, { zoom: cover });
        else if (has('_plate')) FK.plate(g, spec.id + '_plate', { cover });
        else placeholderPlate(g, light, seed);
      });
      if (fxs.includes('mist')) { // twice the frame wide: a pan at depth .6 must not show the band's edge
        cam.layer(0.6, g => {
          g.save(); g.translate(-W / 2, 0); g.scale(2, 1);
          FK.haze(g, { y: H * 0.64, h: H * 0.16, a: 0.16, t }); g.restore();
        });
      }
      cam.layer(1, g => {
        const s = spec.subject;
        if (s) {
          const dir = s.motion === 'drift-left' ? -1 : s.motion === 'drift-right' ? 1 : 0, bob = s.motion === 'bob';
          const x = s.x * W + dir * 80 * (FK.clamp(u) - 0.5), y = s.y * H + (bob ? 4 * Math.sin(t * 2.4) : 0);
          if (has('_subj')) {
            const el = FK.img(spec.id + '_subj').el, k = (s.h * H) / el.naturalHeight;
            const br = s.motion === 'breathe' ? FK.rig.breath(t) : 0;
            FK.sprite(g, spec.id + '_subj', x, y, { sx: k, sy: k * (1 + br), form: FK.LIGHT[light],
              shadow: { w: el.naturalWidth * k * 0.9, h: 26, a: 0.4 } });
          } else placeholderSubject(g, x, y, s.h * H);
        }
        props.forEach(p => { // motion: still, breathe, bob, drift-left/right, rise (up half the frame, shrinking)
          const r = FK.ease.inOut3(FK.clamp(u)), rise = p.motion === 'rise' ? r : 0, el = FK.img(spec.id + '_' + p.name).el;
          const dir = p.motion === 'drift-left' ? -1 : p.motion === 'drift-right' ? 1 : 0;
          const x = (p.x ?? 0.5) * W + dir * 80 * (FK.clamp(u) - 0.5) + 30 * Math.sin(t * 1.3) * rise;
          const y = (p.y ?? 0.5) * H - 0.5 * H * rise + (p.motion === 'bob' ? 4 * Math.sin(t * 2.4) : 0);
          const k = ((p.h ?? 0.1) * H) / el.naturalHeight * (1 - 0.4 * rise);
          const br = p.motion === 'breathe' ? FK.rig.breath(t) : 0;
          FK.sprite(g, spec.id + '_' + p.name, x, y, { sx: k, sy: k * (1 + br), rot: rise ? 0.06 * Math.sin(t * 1.7) : 0 });
        });
        if (fxs.includes('motes')) FK.motes(g, t, { soft: true, n: 18, seed, rect: [-200, 0, W + 400, H] });
        if (fxs.includes('petals')) FK.petals(g, t, { n: 16, seed, rect: [-200, -100, W + 400, H + 100] });
      });
      if (fxs.includes('shafts')) FK.shafts(g, t, { n: 2, seed });
      if (spec.fg && has('_fg')) cam.layer(1.5, g => {
        const el = FK.img(spec.id + '_fg').el, w = el.naturalWidth, h = el.naturalHeight, sd = spec.fg.side || 'left';
        const k = sd === 'bottom' ? (W * 1.1) / w : (H * 0.95) / h, hug = 1.2 * (sd === 'bottom' ? oy : ox);
        const o = sd === 'left' ? { x: -W * 0.05 + hug, y: H * 0.5, ax: 0, ay: h / 2 }
          : sd === 'right' ? { x: W * 1.05 + hug, y: H * 0.5, ax: w, ay: h / 2 }
            : { x: W / 2, y: H * 1.03 + hug, ax: w / 2, ay: h };
        FK.blurred(g, 6, g2 => FK.sprite(g2, spec.id + '_fg', o.x, o.y, { s: k, ax: o.ax, ay: o.ay }));
      });
      FK.grade(g, GRADE[light] || GRADE.day); FK.vignette(g, 0.3);
    } });
  };
})();
