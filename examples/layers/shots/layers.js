// "layers": one painted-paper landscape that gains a technique at a time. Pure in t; no image, video or font files.
(() => {
  const NAMES = ['parallax', 'shading', 'particles', 'camera', 'grade'], WIPE = 0.6, TAU = Math.PI * 2;
  const CAP = [['1  flat shapes', 'flat fills on one card; the camera pans'],
    ['2  + parallax', 'each layer gets a depth: far moves slow, near moves fast'],
    ['3  + shading', 'gradients, haze with distance, form shadow, cast shadow, reflection'],
    ['4  + particles', 'petals, motes, grass in wind, steam, glints: all pure functions of time'],
    ['5  + camera', 'an eased move: push in, tilt, follow the bird, foreground out of focus'],
    ['6  + grade', 'warm lift, bloom, vignette, grain']];
  const DEEP = { sky: .04, far: .12, mid: .25, lake: .4, hill: .55, med: 1, fg: 1.7 };
  const FLAT = { sky: 1, far: 1, mid: 1, lake: 1, hill: 1, med: 1, fg: 1 };
  const grad = (q, st) => { st.forEach(([p, c]) => q.addColorStop(p, c)); return q; };
  const lg = (g, x0, y0, x1, y1, st) => grad(g.createLinearGradient(x0, y0, x1, y1), st);
  const rg = (g, x, y, r0, r1, st) => grad(g.createRadialGradient(x, y, r0, x, y, r1), st);
  const far = x => 290 - 70 * FK.noise(x / 240, 1, 4) - 25 * Math.abs(Math.sin(x / 130));
  const mid = x => 360 - 28 * FK.noise(x / 180, 2, 5) - 10 * Math.sin(x / 70);
  const R = FK.rail([[-500, 446], [3000, 446]]), GLINT = { pt: (x, y) => [x, y] };
  // ridge: polyline top edge filled with c; flank darkens each right-descending segment (light from upper left)
  const ridge = (g, f, base, c, flank) => {
    g.fillStyle = c; g.beginPath(); g.moveTo(-500, base); for (let x = -500; x <= 3000; x += 25) g.lineTo(x, f(x));
    g.lineTo(3000, base); g.fill();
    if (flank) for (let x = -500; x < 3000; x += 25) {
      const y0 = f(x), y1 = f(x + 25); if (y1 < y0 + 1) continue;
      g.fillStyle = lg(g, 0, y0, 0, y0 + 120, [[0, 'rgba(30,50,90,.42)'], [1, 'rgba(30,50,90,0)']]);
      g.beginPath(); g.moveTo(x, y0); g.lineTo(x + 25, y1); g.lineTo(x + 25, y0 + 120); g.lineTo(x, y0 + 120); g.fill();
    }
  };
  const arch = (g, i) => {
    const cx = 433.5 + i * 107; g.moveTo(cx + 40, 522); g.ellipse(cx, 522, 40, 48, 0, 0, Math.PI, true); return cx;
  };
  // viaduct: cream wall with ten round arch holes (even-odd) and a deck cap; S adds the dark soffit and a shaded wall
  const viaduct = (g, S) => {
    g.fillStyle = S ? lg(g, 380, 0, 1450, 0, [[0, '#f4ead0'], [1, '#d6c8a4']]) : '#e6dcc0';
    g.beginPath(); g.rect(380, 452, 1070, 70); for (let i = 0; i < 10; i++) arch(g, i);
    g.fill('evenodd');
    if (S) for (let i = 0; i < 10; i++) {
      g.save(); g.beginPath(); const cx = arch(g, i); g.clip();
      g.fillStyle = lg(g, 0, 474, 0, 522, [[0, 'rgba(50,38,34,.8)'], [1, 'rgba(50,38,34,.15)']]);
      g.fillRect(cx - 41, 470, 82, 54); g.strokeStyle = 'rgba(110,90,62,.7)'; g.lineWidth = 5; g.stroke(); g.restore();
    }
    g.fillStyle = S ? '#bfb08c' : '#d4c8a6'; g.fillRect(372, 444, 1086, 14);
  };
  // lake reflection: ridges and viaduct mirrored about their waterlines, drawn in rippled 3 px rows (sine row offsets)
  const reflect = (g, t, s, d) => {
    for (let y = 405; y < 680; y += 3) {
      g.save(); g.beginPath(); g.rect(-600, y, 3800, 3); g.clip(); g.globalAlpha = .45;
      g.translate(1.2 * (1 + (y - 405) / 60) * Math.sin(y * .21 + t * 1.4), 0);
      [[far, d.far, '#a8bfd8'], [mid, d.mid, '#5f86bb']].forEach(([f, dd, c]) => {
        g.save(); g.translate((d.lake - dd) * s, 810); g.scale(1, -1); ridge(g, f, 405, c, false); g.restore();
      });
      g.save(); g.translate((d.lake - d.hill) * s, 1044); g.scale(1, -1); viaduct(g, false); g.restore(); g.restore();
    }
  };
  const blade = (g, x, y, h, w, sw) => { // one grass blade: quadratic curves, tip bent by sway
    g.beginPath(); g.moveTo(x - w, y); g.quadraticCurveTo(x - w * .3 + sw * .5, y - h * .6, x + sw, y - h);
    g.quadraticCurveTo(x + w * .5 + sw * .5, y - h * .6, x + w, y); g.fill();
  };
  // folded paper bird, facing left: body, beak, tail and two wing triangles (flap = scale y of the wing triangles)
  const bird = (g, t, sc, ang) => {
    const f = .15 + .85 * Math.sin(t * 12);
    const tri = (c, p) => {
      g.fillStyle = c; g.beginPath(); p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](...q)); g.fill();
    };
    g.save(); g.rotate(ang); g.scale(sc, sc);
    g.save(); g.translate(8, -2); g.scale(1, f * .8); tri('#e4ded0', [[-18, 0], [20, 0], [38, -44]]); g.restore();
    tri('#fbf8f0', [[-58, 0], [22, -14], [22, 14]]); tri('#d8d1c0', [[-58, 0], [-38, -9], [-38, 5]]);
    tri('#ece6d8', [[16, -12], [16, 12], [62, -3]]);
    g.save(); g.translate(-4, 2); g.scale(1, f); tri('#fffdf8', [[-22, 0], [20, 0], [30, -54]]); g.restore();
    g.strokeStyle = 'rgba(120,110,90,.5)'; g.lineWidth = 1.2; g.beginPath();
    g.moveTo(-58, 0); g.lineTo(22, 0); g.stroke();
    g.restore();
  };
  const car = (g, x, y, i, S) => { // loco (i = 0) or cream car; wheels sit on the deck at y; x = centre
    const body = i ? ['#fff6dc', '#e0d2b0', '#f0e6cc'] : ['#e0584a', '#a8352e', '#c8463c'];
    g.save(); g.translate(x, y); g.fillStyle = '#3a3a44';
    [-30, -16, 16, 30].forEach(wx => { g.beginPath(); g.arc(wx, -6, 6, 0, TAU); g.fill(); });
    g.fillStyle = S ? lg(g, 0, -38, 0, -12, [[0, body[0]], [1, body[1]]]) : body[2];
    g.beginPath(); g.roundRect(-44, -38, 88, 26, 4); g.fill(); g.fillStyle = '#c8463c';
    if (i) {
      g.fillRect(-44, -22, 88, 5); g.fillStyle = '#6c8fb4';
      [-30, -10, 10, 30].forEach(wx => g.fillRect(wx - 6, -34, 12, 9));
    } else {
      g.fillStyle = '#3d3d48'; g.fillRect(24, -48, 9, 11); g.fillRect(-38, -46, 28, 10);
      g.fillStyle = '#6c8fb4'; g.fillRect(-32, -42, 12, 9);
    }
    g.restore();
  };
  const grain = (() => { // fine noise tile: a pure function of the frame index (cached while the frame repeats)
    const k = FK.mk(1280, 720), x = k.getContext('2d'); let last = -1;
    return (g, f) => {
      if (f !== last) {
        const im = x.createImageData(1280, 720);
        for (let i = 0; i < 1280 * 720; i++) { const v = FK.hash(i, f) * 255; im.data.set([v, v, v, 255], i * 4); }
        x.putImageData(im, 0, 0); last = f;
      }
      g.save(); g.globalCompositeOperation = 'overlay'; g.globalAlpha = .04; g.drawImage(k, 0, 0); g.restore();
    };
  })();
  const small = FK.mk(320, 180);
  const bloom = g => { // bright parts, blurred, screened back over the picture
    const x = small.getContext('2d'); x.clearRect(0, 0, 320, 180); x.filter = 'brightness(.85) contrast(3.4) blur(6px)';
    x.drawImage(g.canvas, 0, 0, g.canvas.width, g.canvas.height, 0, 0, 320, 180); x.filter = 'none';
    g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = .12;
    g.drawImage(small, 0, 0, 1280, 720); g.restore();
  };
  function scene(g, t, on, FK) {
    const S = on.shading, P = on.particles, d = on.parallax ? DEEP : FLAT, T = FK.at('particles'), Tc = FK.at('camera');
    const bp = tt => FK.spline([[-.4, 2100, 190], [0, 1950, 200], [2.2, 1700, 250], [4.2, 1320, 330], [5.7, 990, 300],
      [7.2, 650, 190], [7.8, 520, 150], [8.3, 420, 120]].map(([a, x, y]) => [a + T, x, y]), FK.clamp(tt, T, T + 7.8));
    // camera: linear pan, then an eased hand-over (weight 0, zero slope at the cue: no jump) to a push-in on the bird
    const w = on.camera ? FK.prog(t, Tc, Tc + 1.6, 'inOut') : 0, bt = bp(t - .3), lin = 640 + 60 * t;
    const cx = lin + w * (Math.max(bt[0] - 110, 800) - lin), cy = 360 + w * FK.clamp((bt[1] - 330) * .35, -70, 60);
    const cam = FK.camera(g, { x: cx, y: cy, zoom: 1 + .25 * w, t }), s = cx - 640;
    const haze = (dd, o) => cam.layer(dd, g => { g.translate(s * dd - 200, 0); g.scale(1.6, 1); FK.haze(g, o); });
    const wind = i => P ? 7 * FK.noise(i / 5 + t * .6, 2, 9) + 5 * Math.sin(t * 1.7 + i * .4) : 0;
    cam.layer(d.sky, g => { // sky, sun, clouds, gulls
      g.fillStyle = S ? lg(g, 0, -100, 0, 420, [[0, '#4f9ad6'], [.6, '#9fd0ef'], [1, '#e4f2f4']]) : '#8cc4ea';
      g.fillRect(-900, -400, 4000, 1100);
      if (S) {
        g.fillStyle = rg(g, 300, 110, 20, 300, [[0, 'rgba(255,246,200,.5)'], [1, 'rgba(255,246,200,0)']]);
        g.fillRect(-100, -200, 800, 620);
      }
      g.fillStyle = '#fff2b0'; g.beginPath(); g.arc(300, 110, 40, 0, TAU); g.fill();
      [[560, 130, 1], [960, 90, .8], [1300, 150, 1.1]].forEach(([x, y, k]) => [0, 1].forEach(pass => {
        if (!S && pass === 0) return; g.fillStyle = pass ? '#fbfdff' : '#b9cfe4';
        [[0, 0, 60, 24], [-48, 8, 40, 18], [52, 9, 46, 19], [8, -15, 38, 22]].forEach(([a, b, rx, ry]) => {
          g.beginPath(); g.ellipse(x + a * k, y + (b + (1 - pass) * 7) * k, rx * k, ry * k, 0, 0, TAU); g.fill();
        });
      }));
      if (P) {
        g.strokeStyle = '#55657a'; g.lineWidth = 2;
        [[420, 220, 0], [480, 245, 1.7], [1010, 205, 3.1]].forEach(([x, y, ph]) => {
          const f = Math.sin(t * 6 + ph), X = x + 14 * t; g.beginPath(); g.moveTo(X - 12, y - 6 * f);
          g.quadraticCurveTo(X - 5, y - 8 * f - 3, X, y); g.quadraticCurveTo(X + 5, y - 8 * f - 3, X + 12, y - 6 * f);
          g.stroke();
        });
      }
    });
    cam.layer(d.far, g => { // far snow ridge
      ridge(g, far, 440, S ? '#8ea8c8' : '#c9d9e8', S);
      if (S) { // snow caps: white fading out below the peaks, clipped to the ridge
        g.save(); g.beginPath(); g.moveTo(-500, 440); for (let x = -500; x <= 3000; x += 25) g.lineTo(x, far(x));
        g.lineTo(3000, 440); g.clip();
        g.fillStyle = lg(g, 0, 190, 0, 300, [[0, '#ffffff'], [1, 'rgba(255,255,255,0)']]);
        g.fillRect(-500, 150, 3600, 160); g.restore();
      }
    });
    if (S) haze(d.far, { y: 350, h: 90, c: '#eaf4fa', a: .32 });
    cam.layer(d.mid, g => ridge(g, mid, 440, S ? '#5f86bb' : '#7d9fcc', S));
    if (S) haze(d.mid, { y: 385, h: 50, c: '#eaf4fa', a: .3 });
    cam.layer(d.lake, g => { // lake strip: gradient, reflection, glints
      g.fillStyle = S ? lg(g, 0, 405, 0, 620, [[0, '#a6d9ee'], [.4, '#4fa5d9'], [1, '#2a7bbd']]) : '#57a7da';
      g.fillRect(-900, 405, 4000, 500); if (S) reflect(g, t, s, d);
      if (P) FK.glints(g, GLINT, { x: -300, y: 415, w: 2800, h: 170 }, t, { n: 26, seed: 4, size: 5, a: .85 });
    });
    cam.layer(d.hill, g => { // near hills (coast, grassy top), viaduct, train
      [[-500, 380, -100, 400, [[-500, 780]], [[374, 500], [336, 568], [270, 650], [200, 780]]],
        [1430, 3000, 1450, 2100, [[1610, 780], [1540, 650], [1474, 568], [1436, 500]], [[3000, 780]]]
      ].forEach(([x0, x1, a, b, p0, p1]) => {
        g.fillStyle = S ? lg(g, a, 0, b, 0, [[0, '#9ad274'], [1, '#4a8844']]) : '#7cb85c'; g.beginPath();
        g.moveTo(...p0[0]); p0.slice(1).forEach(p => g.lineTo(...p));
        for (let x = x0; x <= x1; x += 25) g.lineTo(x, 456 + 7 * FK.noise(x / 90, 3, 2));
        p1.forEach(p => g.lineTo(...p)); g.fill();
      });
      viaduct(g, S); const D = 330 + 62 * t, c = i => D - 46 - 98 * i;
      if (S) { g.fillStyle = 'rgba(40,30,60,.3)'; g.fillRect(c(2) - 40, 458, 98 * 2 + 100, 12); } // cast shadow
      g.fillStyle = '#554f58'; g.fillRect(-500, 445, 3500, 2);
      [2, 1, 0].forEach(i => { const p = R.place(R.dAt(c(i)), 44); car(g, p.x, p.y, i, S); });
      if (P) for (let i = 0; i < 6; i++) { // steam: puff i left the chimney at te, then drifts back and up
        const a = (t * .9 + i / 6) % 1, te = t - a / .9, sx = 330 + 62 * te - 18 - a * 24;
        g.fillStyle = `rgba(255,255,255,${.9 * (1 - a)})`; g.beginPath(); g.arc(sx, 396 - a * 60, 6 + a * 16, 0, TAU);
        g.fill();
      }
    });
    if (S) haze(d.hill, { y: 480, h: 70, c: '#f4f8ee', a: .1 });
    cam.layer(d.med, g => { // meadow, winding sand path, one tree
      g.fillStyle = S ? lg(g, 0, 600, 0, 720, [[0, '#b2de78'], [1, '#68aa46']]) : '#92c860'; g.beginPath();
      g.moveTo(-600, 800);
      for (let x = -600; x <= 3200; x += 30) g.lineTo(x, 600 + 8 * FK.noise(x / 140, 5, 6));
      g.lineTo(3200, 800); g.fill();
      const py = x => 660 + 22 * Math.sin(x / 170) + 8 * Math.sin(x / 57);
      [[S ? 40 : 0, '#c9ad76'], [32, S ? '#ecdca8' : '#e6d3a0']].forEach(([lw, c]) => {
        if (!lw) return; g.strokeStyle = c; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath();
        g.moveTo(-300, py(-300));
        for (let x = -270; x <= 2900; x += 30) g.lineTo(x, py(x));
        g.stroke();
      });
      const tx = 780, ty = 626;
      if (S) { // tree: cast shadow on the ground and dappled shade
        g.fillStyle = 'rgba(40,52,76,.3)'; g.beginPath(); g.ellipse(tx + 70, ty + 8, 120, 15, 0, 0, TAU); g.fill();
        FK.dapple(g, t, [tx - 30, ty - 6, 220, 34], { a: .45, c: '#2c5a44', sz: 26, seed: 1 });
      }
      g.fillStyle = S ? lg(g, tx - 10, 0, tx + 10, 0, [[0, '#9a6b42'], [1, '#5e3e26']]) : '#7a5232';
      g.beginPath(); g.moveTo(tx - 10, ty); g.lineTo(tx - 6, ty - 90); g.lineTo(tx + 6, ty - 90);
      g.lineTo(tx + 11, ty); g.fill();
      [[0, -125, 62], [-46, -100, 44], [48, -102, 46], [8, -168, 44]].forEach(([a, b, r]) => {
        const X = tx + a, Y = ty + b, lit = [[0, '#8fd064'], [.55, '#4f9a48'], [1, '#2f6e3a']];
        g.fillStyle = S ? rg(g, X - .35 * r, Y - .4 * r, r * .1, r * 1.05, lit) : '#4e9a48';
        g.beginPath(); g.arc(X, Y, r, 0, TAU); g.fill();
      });
    });
    const fg = g => { // foreground blades (sway in wind) and flowers
      for (let i = 0; i < 190; i++) {
        const x = -300 + i * 17 + (FK.hash(i, 1) - .5) * 12, h = 38 + 52 * FK.hash(i, 2);
        g.fillStyle = S ? ['#3f8a3a', '#58a844', '#2f7a3a'][i % 3] : '#6fb04a';
        blade(g, x, 745, h, 6 + 3 * FK.hash(i, 3), wind(i));
      }
      for (let i = 0; i < 14; i++) {
        const x = -250 + i * 215 + 90 * FK.hash(i, 4), y = 745 - 90 - 80 * FK.hash(i, 5), sw = wind(i * 3);
        g.strokeStyle = '#3d8a3a'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, 750);
        g.quadraticCurveTo(x + sw * .3, y + 50, x + sw, y); g.stroke();
        g.fillStyle = ['#ffffff', '#ffd95a', '#f08aa5'][i % 3]; g.beginPath(); g.arc(x + sw, y, 10, 0, TAU); g.fill();
        g.fillStyle = '#e9a23b'; g.beginPath(); g.arc(x + sw, y, 4, 0, TAU); g.fill();
      }
    };
    cam.layer(d.fg, g => (on.camera ? FK.blurred(g, 7, fg) : fg(g)));
    if (P) cam.layer(1, g => { // the paper bird, in focus, swelling as it passes close to the camera
      const b = bp(t), b2 = bp(t + .05);
      const sc = FK.keys([[T, .5], [T + 2.5, .9], [T + 4.7, 2.4], [T + 6.2, 1.5], [T + 7.8, .8]], t);
      g.translate(b[0], b[1]); bird(g, t, sc, Math.atan2(-(b2[1] - b[1]), -(b2[0] - b[0])));
    });
    if (P) { // petals and motes in screen space
      FK.petals(g, t, { n: 48, seed: 3, rect: [0, 0, 1280, 720], wind: 55, size: [4, 8], c: ['#f7b3c6', '#ffffff'] });
      FK.motes(g, t, { n: 30, seed: 5, rect: [0, 250, 1280, 450], soft: true, size: [4, 10], a: .7 });
    }
    if (on.grade) {
      FK.grade(g, [{ mode: 'soft-light', c: '#ffc98a', a: .3 }]); bloom(g); FK.vignette(g, .42, .5);
      grain(g, Math.round(t * 30));
    }
  }

  FK.shot({ id: 'layers', assets: [], draw(g, t, u, FK) {
    const cues = NAMES.map(n => FK.at(n)), on = {}; NAMES.forEach((n, i) => { on[n] = t >= cues[i] + WIPE; });
    const k = NAMES.findIndex((n, i) => t >= cues[i] && t < cues[i] + WIPE);
    if (k < 0) scene(g, t, on, FK); else { // wipe: old look everywhere, then the new look left of the line
      const wx = 1280 * FK.prog(t, cues[k], cues[k] + WIPE, 'inOut');
      scene(g, t, on, FK); g.save(); g.beginPath(); g.rect(0, 0, wx, 720); g.clip();
      scene(g, t, { ...on, [NAMES[k]]: true }, FK); g.restore();
      g.fillStyle = 'rgba(255,255,255,.92)'; g.fillRect(wx - 1, 0, 2, 720);
    }
    // captions: outside the camera, after the grade, never under the wipe
    const n = cues.filter(c => t >= c).length, off = 1 - FK.prog(t, FK.at('captions_off'), FK.at('captions_off') + .4);
    const wd = i => {
      g.font = '600 30px sans-serif'; const a = g.measureText(CAP[i][0]).width; g.font = '20px sans-serif';
      return Math.max(a, g.measureText(CAP[i][1]).width) + 44;
    };
    const e = n ? FK.prog(t, cues[n - 1], cues[n - 1] + .35) : 1, cw = n ? FK.lerp(wd(n - 1), wd(n), e) : wd(0);
    g.save(); g.globalAlpha = off; g.fillStyle = 'rgba(16,24,36,.64)'; g.beginPath();
    g.roundRect(32, 590, cw, 106, 16); g.fill();
    for (let i = 0; i < 6; i++) {
      g.fillStyle = i <= n ? '#ffd36a' : 'rgba(255,255,255,.28)'; g.fillRect(52 + i * 20, 604, 13, 13);
    }
    [n - 1, n].forEach((ci, j) => {
      if (ci < 0) return; g.globalAlpha = off * (j ? e : 1 - e);
      g.fillStyle = '#fff'; g.font = '600 30px sans-serif'; g.fillText(CAP[ci][0], 52, 650);
      g.fillStyle = '#dbe6f0'; g.font = '20px sans-serif'; g.fillText(CAP[ci][1], 52, 681);
    });
    g.restore();
  } });
})();
