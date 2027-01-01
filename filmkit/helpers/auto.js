// filmkit helper auto (needs helpers particles + look): FK.auto(spec) registers one shot from a plan.json shot
// ({id, camera, subject, props, mid, fg, fx, light, clip}). Art missing from manifest.json is drawn as a placeholder.
// Layers by depth .35 plate, .6 mist, .8 mid, 1 subject, 1.5 foreground. Pure in t.
(() => {
  const FK = window.FK;
  let man;
  const manifest = () => { // read once, synchronously: which art exists decides the shot's assets
    if (!man) {
      try {
        const x = new XMLHttpRequest(); x.open('GET', '/manifest.json', false); x.send();
        man = JSON.parse(x.responseText);
      }
      catch { man = {}; }
    }
    return man;
  };
  const MOVES = { // camera at eased progress e: [x offset, y offset, zoom] in logical px / zoom; a = camera.amount
    push: (e, a) => [0, 0, 1 + 0.12 * a * e], pull: (e, a) => [0, 0, 1 + 0.12 * a * (1 - e)],
    'pan-left': (e, a) => [-160 * a * (2 * e - 1), 0, 1],
    'pan-right': (e, a) => [160 * a * (2 * e - 1), 0, 1],
    rise: (e, a) => [0, -120 * a * e, 1], track: () => [0, 0, 1], // track: x follows the walker (below)
    drift: (e, a) => [40 * a * (2 * e - 1), 0, 1 + 0.04 * a * e],
  };
  const MAXPAN = { 'pan-left': [160, 0], 'pan-right': [160, 0], rise: [0, 120], drift: [40, 0] }; // [x, y] px x amount
  const GRADE = { day: [{ mode: 'soft-light', c: '#ffd9a0', a: 0.3 }],
    dusk: [{ mode: 'multiply', c: '#ffb878', a: 0.4 }], dawn: [{ mode: 'soft-light', c: '#ffc8c0', a: 0.35 }] };
  const SKY = { day: ['#bcd8ea', '#f3e6c8'], dusk: ['#5d4a7a', '#f0a070'], dawn: ['#8fa0c8', '#f6c0a8'] };
  const HILL = { day: ['#9db78b', '#6f9a6a', '#4f7d55'], dusk: ['#7a5a78', '#5a3f66', '#3a2c4f'], dawn: ['#8a8aa0', '#6a7490', '#4a5878'] };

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

  // Pure wind sway for held-shot mid/fg layers: angle in rad (|rot| <= 0.6 deg), period 3..5 s, seeded by shot id + layer.
  // Non-zero at t=0 by design so wind is already moving at shot start.
  const windSway = (t, seed, layer = 0) => {
    const amp = (0.35 + 0.25 * FK.hash(seed, 1 + layer)) * Math.PI / 180;
    const period = 3 + 2 * FK.hash(seed, 3 + layer), phase = (FK.hash(seed, 7 + layer) + layer * 0.37) * Math.PI * 2;
    return amp * Math.sin(Math.PI * 2 * t / period + phase);
  };

  FK.auto = spec => {
    if (spec.scale && spec.subject) spec = { ...spec, subject: { ...spec.subject, h: spec.subject.h * spec.scale } }; // shot scale: figure size relative to the plate
    const m = manifest(), has = k => !!(m.images || {})[spec.id + k], light = spec.light || 'day';
    const hasClip = !!(m.clips || {})[spec.id + '_clip'], fxs = spec.fx || [];
    const seed = [...String(spec.id)].reduce((a, ch) => a + ch.charCodeAt(0), 1); // a plan id may be a number (make stringifies it when writing, but FK.auto takes a plan shot as read)
    const props = (spec.props || []).filter(p => has('_' + p.name));   // extra keyed sprites, art/<id>_<name>.png
    const gait = spec.subject && ['walk', 'run'].includes(spec.subject.motion) ? spec.subject.motion : null;
    const held = !!(spec.subject && !gait && !hasClip && !spec.clip && spec.subject.motion === 'breathe');
    const gid = 'gait_' + gait, cyc = gait && (m.cycles || {})[gid];   // cycle art (manifest cycles.gait_walk|gait_run); without it a placeholder travels
    const assets = ['_plate', '_cast', '_subj', '_mid', '_fg'].concat(props.map(p => '_' + p.name)).filter(has).map(k => spec.id + k)
      .concat(hasClip ? [spec.id + '_clip'] : []).concat(cyc ? [gid] : []);
    const c = spec.camera || { move: 'push', amount: 1 }, a = c.amount ?? 1, mv = MOVES[c.move] || MOVES.push, trk = c.move === 'track';
    const castShot = !!(spec.clip && spec.clip.cast), pk = castShot && has('_cast') ? '_cast' : has('_plate') ? '_plate' : null; // cast keyframe shows the character
    FK.shot({ id: spec.id, assets, draw(g, t, u) {
      const W = FK.W, H = FK.H, e = FK.ease.inOut3(FK.clamp(u)), [ox, oy, zoom] = mv(e, a);
      const [px, py] = (MAXPAN[c.move] || [0, 0]).map(v => v * a), cx = W / 2 + ox, cy = H / 2 + oy;
      const gs = spec.subject, gd = (gs && gs.dir) || 1; let dist, kk = 1;
      if (gait) { // world px walked after tt s: pace cycles/s x stride, in screen px (k scales the cycle art)
        const fr = cyc && FK.A[gid].frames[0]; kk = fr ? (gs.h * H) / fr.naturalHeight : 1;
        const st = cyc ? cyc.stride : gs.h * H * 0.9; // wide shots: the walker stays in frame (<= .45 W), cadence follows distance so the feet stay planted
        const sec = spec.seconds > 0 ? spec.seconds : 0;
        const pc = trk ? gs.pace : Math.min(gs.pace, 0.45 * W / Math.max(sec * st * kk, 1e-9)); dist = tt => pc * tt * st * kk;
      }
      // track = the anime walk: the walker holds its place on screen (feet below the frame edge, make sets y > 1), the camera
      // pans 160 px x amount in the walking direction and the plate slides by parallax. Following the true walking distance
      // would need ~1600 px of plate per shot (a 2.3x zoom); with the feet out of frame nothing can be seen to slide.
      const tx = trk ? gd * 160 * a * (2 * e - 1) : 0, tmax = trk ? 160 * a : 0;
      const pd = 0.35, cover = 1.04 + 2 * pd * Math.max(px / W, py / H, tmax / W); // CANVAS.md Gotchas: no edge at depth .35
      const cam = FK.camera(g, { x: cx + tx, y: cy, zoom, t });
      cam.layer(pd, g => {
        if (hasClip) FK.clip(g, spec.id + '_clip', t, { zoom: cover });
        else if (pk) FK.plate(g, spec.id + pk, { cover });
        else placeholderPlate(g, light, seed);
      });
      const edge = (lg, sfx, cfg, blur, depth, rot) => {
        const el = FK.img(spec.id + sfx).el, w = el.naturalWidth, h = el.naturalHeight, sd = cfg.side || 'left';
        const ov = (cfg.overlap || 0) * W, hug = depth * 0.8 * (sd === 'bottom' ? oy : ox + tx);
        // overlap grows the layer inward from its off-screen outer edge so the cut border never enters the frame
        // a bottom layer cannot hug horizontally, so its width covers the camera's pan at its depth
        const k = (sd === 'bottom' ? (W * 1.1 + 2 * depth * Math.max(px, tmax)) / w : (H * 0.95) / h) + (ov ? (sd === 'bottom' ? ov / h : ov / w) : 0);
        // side layers stand below the frame (y 1.04 H): at .975 H the sprite's cut bottom edge showed as a blurred box
        const o = sd === 'left' ? { x: -W * 0.05 + hug, y: H * 1.04, ax: 0, ay: h }
          : sd === 'right' ? { x: W * 1.05 + hug, y: H * 1.04, ax: w, ay: h }
            : { x: W / 2, y: H * 1.03 + hug, ax: w / 2, ay: h };
        FK.blurred(lg, blur, g2 => FK.sprite(g2, spec.id + sfx, o.x, o.y, { s: k, ax: o.ax, ay: o.ay, rot }));
      };
      if (fxs.includes('mist')) { // twice the frame wide: a pan at depth .6 must not show the band's edge
        const mm = W / 2; // a pan of 160 px at depth .6 stays inside the doubled band
        cam.layer(0.6, g => {
          g.save(); g.translate(-mm, 0); g.scale((W + 2 * mm) / W, 1);
          FK.haze(g, { y: H * 0.64, h: H * 0.16, a: 0.16, t }); g.restore();
        });
      }
      if (spec.mid && has('_mid')) cam.layer(0.8, g => edge(g, '_mid', spec.mid, 2, 0.8, held ? windSway(t, seed, 0) : 0)); // hugs 80% of the depth shift, like fg at 1.5
      cam.layer(1, g => {
        const s = spec.subject;
        if (s && gait) {
          const x = s.x * W + (trk ? tx : gd * dist(t)), y = s.y * H; // tracked: rides with the camera
          if (cyc) {
            const w = FK.rig.walk(dist(t), { n: cyc.n || cyc.frames.length, stride: cyc.stride, s: kk, bob: (gait === 'run' ? 0.025 : 0.012) * s.h * H });
            const fr = FK.A[gid].frames[w.frame];
            FK.shadow(g, x, y, fr.naturalWidth * kk * 0.6, 26, { a: 0.4 }); // the shadow stays on the ground
            FK.sprite(g, gid, x, y - w.bob, { frame: w.frame, sx: gd * kk, sy: kk, form: FK.LIGHT[light] });
          } else placeholderSubject(g, x, y, s.h * H);
        } else if (s) {
          const dir = s.motion === 'drift-left' ? -1 : s.motion === 'drift-right' ? 1 : 0, bob = s.motion === 'bob';
          const x = s.x * W + dir * 80 * (FK.clamp(u) - 0.5), y = s.y * H + (bob ? 4 * Math.sin(t * 2.4) : 0);
          if (has('_subj')) {
            const el = FK.img(spec.id + '_subj').el, k = (s.h * H) / el.naturalHeight;
            const br = s.motion === 'breathe' ? FK.rig.breath(t) : 0;
            if (FK.verbs && FK.verbs.names.includes(s.motion)) { // ride | hold | wave | look: procedural, no cells
              FK.verbs.draw(g, spec.id + '_subj', x, y, t, { motion: s.motion, k, dir: s.dir || 1, u: FK.clamp(u), W, wheels: s.wheels, form: FK.LIGHT[light],
                shadow: { w: el.naturalWidth * k * 0.9, h: 26, a: 0.4 } });
            } else FK.sprite(g, spec.id + '_subj', x, y, { sx: k, sy: k * (1 + br), form: FK.LIGHT[light],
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
        if (fxs.includes('motes')) FK.motes(g, t, { soft: true, n: 18, seed, rect: [-200 + tx, 0, W + 400, H] });
        if (fxs.includes('petals')) FK.petals(g, t, { n: 16, seed, rect: [-200 + tx, -100, W + 400, H + 100] });
      });
      if (fxs.includes('shafts')) FK.shafts(g, t, { n: 2, seed });
      if (spec.fg && has('_fg')) cam.layer(1.5, g => edge(g, '_fg', spec.fg, 6, 1.5, held ? windSway(t, seed, 1) : 0));
      FK.grade(g, GRADE[light] || GRADE.day); FK.vignette(g, 0.3);
    } });
  };
  FK.auto.sway = windSway;
})();
