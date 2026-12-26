// code_only: one 18 s shot drawn with no image or video at all. Each layer of a film-kit shot switches on in turn (cue times in
// timeline.json), with a caption naming the tool. Camera: a slow dolly right and push; layers sit at depths far .1 .. near 1.
(() => {
  const TAU = Math.PI * 2, W = 1920, H = 1080, HZ = 610;                  // HZ: lake horizon row (world px)
  const STEPS = [
    ['sky', 'sky: gradient + drifting cloud puffs', 'FK.keys, FK.noise'],
    ['hills', 'far hills: noise ridges, aerial perspective, depth .25', 'FK.camera layers'],
    ['lake', 'lake: mirrored hills, ripple rings, glints', 'FK.surf (helper water)'],
    ['meadow', 'meadow: grass blades swaying, depth 1', 'FK.noise per blade'],
    ['train', 'train: carriages riding a rail by arc length', 'FK.rail (helper rail)'],
    ['bird', 'paper bird: folded polygon, flap and bank on a spline', 'FK.spline'],
    ['air', 'air: petals and soft motes', 'FK.petals, FK.motes (helper particles)'],
    ['light', 'light: horizon haze and drifting shafts', 'FK.haze, FK.shafts (helper look)'],
    ['grade', 'grade: warm lift and vignette', 'FK.grade, FK.vignette'],
  ];
  const on = (FK, t, name) => FK.clamp((t - FK.at(name)) / .6);         // each layer fades in over 0.6 s from its cue
  const ridge = (x, seed, amp, base) => base - amp * (.55 + .3 * FK.noise(x / 420, 0, seed) + .15 * FK.noise(x / 110, 3, seed + 1));
  const hills = (g, seed, amp, base, col) => {
    g.fillStyle = col; g.beginPath(); g.moveTo(-400, HZ);
    for (let x = -400; x <= W + 400; x += 12) g.lineTo(x, ridge(x, seed, amp, base));
    g.lineTo(W + 400, HZ); g.closePath(); g.fill();
  };
  const SHORE = FK.rail([[-500, 700], [200, 688], [700, 694], [1200, 682], [1700, 690], [2500, 676]]);
  const carriage = (g, p, len, k) => {                                   // one red carriage, wheels on the rail, roof, windows
    g.save(); g.translate(p.x, p.y); g.rotate(p.a);
    g.fillStyle = '#b8342a'; g.fillRect(-len / 2, -46, len, 38); g.fillStyle = '#7a1f1a'; g.fillRect(-len / 2, -12, len, 6);
    g.fillStyle = '#3a2a2a'; g.fillRect(-len / 2 - 2, -52, len + 4, 7);
    g.fillStyle = '#f6e8b8'; for (let i = 0; i < 6; i++) g.fillRect(-len / 2 + 14 + i * (len - 24) / 6, -38, (len - 24) / 6 - 8, 14);
    g.fillStyle = '#222'; for (const wx of [-len / 3, len / 3]) { g.beginPath(); g.arc(wx, -4, 7, 0, TAU); g.fill(); }
    g.restore();
  };
  const crane = (g, x, y, s, flap, bank) => {                            // paper crane: body + two wings that fold about the spine
    g.save(); g.translate(x, y); g.rotate(bank); g.scale(s, s);
    const up = Math.sin(flap), wing = (dir, shade) => {
      g.fillStyle = shade; g.beginPath(); g.moveTo(-10, 0); g.lineTo(24, 0); g.lineTo(4 + 10 * dir, -70 * up * dir - 8); g.closePath(); g.fill();
    };
    wing(-1, '#d9dde6');
    g.fillStyle = '#f4f2ec'; g.beginPath(); g.moveTo(-60, -2); g.lineTo(-14, 6); g.lineTo(30, 4); g.lineTo(62, -26); g.lineTo(40, 8); g.lineTo(-10, 14); g.closePath(); g.fill();
    wing(1, '#ffffff');
    g.strokeStyle = 'rgba(80,90,120,.5)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(-14, 6); g.lineTo(30, 4); g.stroke();
    g.restore();
  };
  FK.shot({
    id: 'layers',
    assets: [],
    draw(g, t, u, FK) {
      const cam = FK.camera(g, { x: FK.lerp(900, 1060, FK.ease.inOut(u)), y: 540, zoom: FK.lerp(1, 1.06, FK.ease.inOut(u)), t });
      g.fillStyle = '#10141c'; g.fillRect(0, 0, W, H);
      // 1 sky
      const k1 = on(FK, t, 'sky');
      cam.layer(.05, g => {
        g.globalAlpha = k1; const gr = g.createLinearGradient(0, -200, 0, HZ);
        gr.addColorStop(0, '#3f8fd8'); gr.addColorStop(.7, '#8cc7ee'); gr.addColorStop(1, '#d8eef8'); g.fillStyle = gr; g.fillRect(-400, -300, W + 800, HZ + 300);
        for (let i = 0; i < 9; i++) {                                    // cloud puffs: clusters of soft discs drifting right
          const cx = ((FK.hash(i, 3) * (W + 800) + 14 * t) % (W + 800)) - 400, cy = 80 + 260 * FK.hash(i, 4), r = 50 + 50 * FK.hash(i, 5);
          for (let j = 0; j < 9; j++) {                                  // hashed discs, taller in the middle, flat-ish base
            const q = FK.hash(i * 9 + j, 6) * 2 - 1, rr = r * (.45 + .45 * FK.hash(i * 9 + j, 7)) * (1 - .4 * Math.abs(q));
            const dx = q * r * 1.5, dy = -(1 - Math.abs(q)) * r * .55 * FK.hash(i * 9 + j, 8) - rr * .2;
            const rg = g.createRadialGradient(cx + dx, cy + dy, 0, cx + dx, cy + dy, rr);
            rg.addColorStop(0, 'rgba(255,255,255,.9)'); rg.addColorStop(.6, 'rgba(250,252,255,.55)'); rg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = rg;
            g.beginPath(); g.arc(cx + dx, cy + dy, rr, 0, TAU); g.fill();
          }
        }
      });
      // 2 hills (two ranges, the far one paler)
      const k2 = on(FK, t, 'hills');
      if (k2 > 0) {
        cam.layer(.15, g => { g.globalAlpha = k2; hills(g, 7, 300, 600, '#8fb3cf'); });
        cam.layer(.3, g => { g.globalAlpha = k2; hills(g, 11, 170, 612, '#4f7f74'); });
      }
      // 3 lake: water band, mirrored hills, rings and glints
      const k3 = on(FK, t, 'lake');
      if (k3 > 0) cam.layer(.4, g => {
        g.globalAlpha = k3; const gr = g.createLinearGradient(0, HZ, 0, H + 100);
        gr.addColorStop(0, '#6aa7cf'); gr.addColorStop(1, '#1f5f8f'); g.fillStyle = gr; g.fillRect(-400, HZ, W + 800, H);
        g.save(); g.globalAlpha = k3 * .35; g.translate(0, 2 * HZ); g.scale(1, -1); hills(g, 11, 170, 612, '#2f5f58'); g.restore();
        g.globalAlpha = k3;
        FK.surf.glints(g, { pt: (x, y) => [x, y], s: 1 }, { x: 200, y: HZ + 20, w: 1500, h: 120 }, t, { n: 30, size: 6 });
        for (const [x, t0] of [[620, 4.4], [1180, 5.6], [880, 7.1], [1420, 9.3]]) FK.surf.ring(g, x, HZ + 70, t0, t, { r1: 90, life: 2.2 });
      });
      // 4 meadow, near: grass blades sway, each on its own noise phase
      const k4 = on(FK, t, 'meadow');
      if (k4 > 0) cam.layer(1, g => {
        g.globalAlpha = k4; g.fillStyle = '#4f8a3a'; g.beginPath(); g.moveTo(-400, H + 60);
        for (let x = -400; x <= W + 400; x += 20) g.lineTo(x, 860 + 26 * FK.noise(x / 300, 0, 4));
        g.lineTo(W + 400, H + 60); g.closePath(); g.fill();
        g.lineCap = 'round';
        for (let i = 0; i < 160; i++) {
          const x = -300 + FK.hash(i, 8) * (W + 600), y = 880 + FK.hash(i, 9) * 220, h = 60 + 90 * FK.hash(i, 10);
          const sw = 18 * FK.noise(t * .6 + i * .37, i, 5) + 10 * Math.sin(t * 1.3 + x / 200);
          g.strokeStyle = FK.hash(i, 11) < .5 ? '#6fae4a' : '#3d7a2c'; g.lineWidth = 3 + 3 * FK.hash(i, 12);
          g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + sw * .3, y - h * .6, x + sw, y - h); g.stroke();
        }
      });
      // 5 train on the shore rail: carriages keep a fixed gap by arc length, so they bend with the track and never leave it
      const k5 = on(FK, t, 'train');
      if (k5 > 0) cam.layer(.45, g => {
        g.globalAlpha = k5; g.fillStyle = '#8a8478'; g.beginPath(); SHORE.pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
        [...SHORE.pts].reverse().forEach(p => g.lineTo(p[0], p[1] + 16)); g.closePath(); g.fill();     // stone causeway under the rail
        g.fillStyle = 'rgba(20,50,80,.25)'; g.fillRect(-500, 700, W + 1000, 22);                       // its shadow on the water
        g.strokeStyle = '#3a3330'; g.lineWidth = 3; g.beginPath(); SHORE.pts.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); g.stroke();
        const head = 120 + 150 * (t - FK.at('train'));
        for (let c = 0; c < 4; c++) { const d = head - c * 168; if (d > 0 && d < SHORE.len) carriage(g, SHORE.place(d, 78), 160, c); }
      });
      // 6 paper bird: Catmull-Rom path, sine flap, banks with its climb
      const k6 = on(FK, t, 'bird');
      if (k6 > 0) cam.layer(.7, g => {
        const tb = t - FK.at('bird'), P = [[0, -120, 520], [2, 500, 380], [4, 1100, 460], [6, 1700, 300], [8, 2300, 360]];
        const [x, y] = FK.spline(P, tb), [x2, y2] = FK.spline(P, tb + .05);
        g.globalAlpha = k6; crane(g, x, y + 6 * Math.sin(tb * 3), 1.6, tb * 9, Math.atan2(y2 - y, x2 - x) * .6);
      });
      // 7 air
      const k7 = on(FK, t, 'air');
      if (k7 > 0) { g.save(); g.globalAlpha = k7; FK.petals(g, t, { n: 28, fall: 50, wind: 70 }); FK.motes(g, t, { soft: true, n: 24 }); g.restore(); }
      // 8 light
      const k8 = on(FK, t, 'light');
      if (k8 > 0) { g.save(); g.globalAlpha = k8; FK.haze(g, { y: HZ - 40, h: 200, a: .16, t }); FK.shafts(g, t, { n: 3, a: .14, angle: Math.atan(.5), rect: [0, -40, W, H + 80] }); g.restore(); }
      // 9 grade
      const k9 = on(FK, t, 'grade');
      if (k9 > 0) { FK.grade(g, [{ c: '#ffe2b8', a: .12 * k9, mode: 'soft-light' }, { c: '#2a2050', a: .06 * k9, mode: 'screen' }]); FK.vignette(g, .35 * k9); }
      // caption: the layer that just switched on (outside the camera, never graded)
      const i = STEPS.reduce((a, s, j) => (t >= FK.at(s[0]) ? j : a), 0), [, what, tool] = STEPS[i], ca = FK.clamp((t - FK.at(STEPS[i][0])) / .3) * FK.clamp((18 - t) / .4);
      g.save(); g.globalAlpha = ca; g.fillStyle = 'rgba(12,14,20,.62)'; g.fillRect(40, 915, 1300, 150);
      g.fillStyle = '#ffffff'; g.font = '600 55px Georgia, serif'; g.fillText(`${i + 1} / ${STEPS.length}  ${what}`, 64, 975, 1240);
      g.fillStyle = '#c8d4e8'; g.font = '55px monospace'; g.fillText(tool, 64, 1040, 1240); g.restore();
    },
  });
})();
