// The Firefly Jar: all five shots drawn in code, papercut (flat shapes, hard offset shadows). Hand-written: no marker line.
(() => {
  const TAU = Math.PI * 2, W = 1920, H = 1080, GY = 880, SEAT = 800, BX = 640;
  const BS = 1.4, FS = 1.3, JAR = [78, -78];                       // boy scale, fox scale, jar centre relative to the seat point
  const { clamp, lerp, ease } = FK;
  const cut = (g, col, fn, off = 5) => {                           // one cut-paper piece: hard shadow, then the shape
    g.save(); g.shadowColor = 'rgba(10,0,20,.45)'; g.shadowOffsetX = off * .5; g.shadowOffsetY = off; g.shadowBlur = 0;
    g.fillStyle = col; g.beginPath(); fn(g); g.fill(); g.restore();
  };
  const ell = (x, y, rx, ry, rot = 0) => g => g.ellipse(x, y, rx, ry, rot, 0, TAU);
  const poly = pts => g => { g.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) g.lineTo(p[0], p[1]); g.closePath(); };
  const lines = (g, pts, col, w) => { g.save(); g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.beginPath();
    g.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) g.lineTo(p[0], p[1]); g.stroke(); g.restore(); };

  const glow = (g, x, y, r, a) => {                                 // the firefly: a warm glow and a tiny body with wings
    g.save(); g.globalCompositeOperation = 'lighter';
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(255,240,140,${a})`);
    gr.addColorStop(.35, `rgba(255,200,70,${a * .45})`); gr.addColorStop(1, 'rgba(255,170,40,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); g.restore();
  };
  const firefly = (g, x, y, t, wings = 1) => {
    const pulse = .75 + .25 * Math.sin(t * 5);
    glow(g, x, y, 70, pulse);
    if (wings) { const f = Math.sin(t * 40) * .5 + .5; g.save(); g.fillStyle = 'rgba(255,255,255,.7)';
      g.beginPath(); g.ellipse(x - 5, y - 8, 4, 9 * (.5 + f), -.5, 0, TAU); g.ellipse(x + 5, y - 8, 4, 9 * (.5 + f), .5, 0, TAU); g.fill(); g.restore(); }
    g.fillStyle = '#fff6b0'; g.beginPath(); g.ellipse(x, y, 4, 7, 0, 0, TAU); g.fill();
    g.fillStyle = '#3a2a20'; g.beginPath(); g.ellipse(x, y - 6, 3.5, 3, 0, 0, TAU); g.fill();
  };

  // boy at the seat point (x, y), facing right, on a stump. o: lid (0 shut..1 lifted), smile (0..1), laugh (0..1), glowIn (firefly in jar)
  const boy = (g, x, y, t, o) => {
    g.save(); g.translate(x, y); g.scale(BS, BS);
    const sw = Math.sin(t * 2.2) * 6;
    cut(g, '#c8281f', poly([[-26, -112], [-100, -92 + sw], [-96, -70 + sw], [-24, -92]]));          // scarf tail in the wind
    cut(g, '#3b4a6b', poly([[-28, -14], [62, -14], [62, 12], [-28, 12]]), 3);                       // thigh
    cut(g, '#3b4a6b', poly([[40, -14], [66, -14], [66, 70], [40, 70]]), 3);                         // shin
    cut(g, '#2a2020', poly([[38, 62], [82, 62], [82, 80], [38, 80]]), 3);                           // boot
    cut(g, '#4a6fa5', poly([[-32, -112], [30, -112], [34, 0], [-32, 0]]));                          // jumper
    cut(g, '#c8281f', ell(0, -112, 36, 15));                                                        // scarf
    cut(g, '#f0c8a0', ell(6, -152, 36, 38));                                                        // head
    cut(g, '#5a3a22', poly([[-34, -150], [-24, -188], [10, -196], [38, -176], [30, -160], [4, -170], [-14, -150]]));
    g.fillStyle = '#2a1a18'; g.beginPath(); g.arc(24, -154, o.laugh > .5 ? 3 : 4, 0, TAU); g.fill();
    g.strokeStyle = '#8a3a2a'; g.lineWidth = 3; g.lineCap = 'round';
    const mk = Math.max(o.smile, o.laugh);
    if (o.laugh > .4) { g.fillStyle = '#7a1f1a'; g.beginPath(); g.ellipse(26, -134, 11, 8 * o.laugh + 2, 0, 0, Math.PI); g.fill(); }
    else { g.beginPath(); g.arc(24, -138 - 4 * mk, 11, .25, Math.PI - .25 - (1 - mk) * 1.4); g.stroke(); }
    cut(g, '#4a6fa5', poly([[-12, -98], [8, -88], [JAR[0] - 8, JAR[1] + 18], [JAR[0] - 10, JAR[1] + 36]]), 3);   // arm to the jar
    // jar: glass body, rim, lid. The lid lifts and tilts away when o.lid > 0.
    const jx = JAR[0], jy = JAR[1];
    g.save(); g.fillStyle = 'rgba(190,225,255,.30)'; g.strokeStyle = 'rgba(230,245,255,.9)'; g.lineWidth = 3;
    g.beginPath(); g.roundRect(jx - 24, jy - 30, 48, 60, 8); g.fill(); g.stroke(); g.restore();
    g.fillStyle = '#6a4a2a'; g.fillRect(jx - 26, jy - 36, 52, 8);
    g.save(); g.translate(jx, jy - 40 - o.lid * 36); g.rotate(-o.lid * .9);
    cut(g, '#8a6a3a', poly([[-27, -6], [27, -6], [27, 6], [-27, 6]]), 3); g.restore();
    cut(g, '#f0c8a0', ell(jx + 2, jy + 36, 9, 9), 2);                                                // hand on the jar
    g.restore();
    return { jx: x + jx * BS, jy: y + jy * BS, rim: [x + jx * BS, y + (jy - 38) * BS] };
  };
  const stump = (g, x, y) => {
    cut(g, '#6a4a3a', poly([[x - 90, y + 2], [x + 90, y + 2], [x + 100, GY + 12], [x - 100, GY + 12]]), 6);
    cut(g, '#a07a56', ell(x, y + 2, 90, 16));
    g.strokeStyle = 'rgba(70,40,30,.5)'; g.lineWidth = 2; g.beginPath(); g.ellipse(x, y + 2, 50, 8, 0, 0, TAU); g.stroke();
  };

  // fox facing LEFT, origin = ground under the body. pose: 'creep' | 'pounce' | 'sit'. ears 0 up .. 1 flat; wide eyes 0..1
  const fox = (g, x, y, t, o) => {
    g.save(); g.translate(x, y); g.scale(-FS, FS);                 // drawn facing right, mirrored
    const pk = o.pk === undefined ? 1 : o.pk, crouch = o.pose === "creep" ? 22 : (o.pose === "pounce" ? 22 * (1 - pk) : (o.pose === "sit" ? 8 : 0)), lift = o.pose === "sit" ? 1 : 0;
    if (o.rot) g.rotate(o.rot);
    if (lift) g.rotate(-.42);
    const tail = Math.sin(t * 2) * 8;
    cut(g, '#d9722b', ell(-120, -52 + crouch + tail * .3, 70, 20, -.15 + tail * .01));              // tail
    cut(g, '#fffaf0', ell(-182, -50 + crouch + tail * .3 + 4, 20, 15, -.15));                       // white tip
    for (const lx of [-60, -36, 40, 62]) {                                                          // legs
      const kick = o.pose === 'pounce' ? (lx > 0 ? -34 : 24) * pk : (o.pose === 'creep' ? Math.sin(t * 5 + lx) * 8 : 0);
      cut(g, '#4a2a1a', poly([[lx - 8, -46 + crouch], [lx + 8, -46 + crouch], [lx + 8 + kick, -2], [lx - 8 + kick, -2]]), 3);
    }
    cut(g, '#d9722b', ell(0, -64 + crouch, 82, 34));                                                // body
    cut(g, '#fffaf0', ell(52, -52 + crouch, 26, 22));                                               // chest
    cut(g, '#d9722b', ell(82, -86 + crouch * .8, 36, 32));                                          // head
    cut(g, '#d9722b', poly([[96, -100 + crouch * .8], [150, -76 + crouch * .8], [100, -64 + crouch * .8]]));  // snout
    cut(g, '#2a1a18', ell(148, -76 + crouch * .8, 6, 5));                                           // nose
    const ea = o.ears * 1.1;                                                                        // ears: up, or flattened back
    for (const ex of [60, 84]) { g.save(); g.translate(ex, -108 + crouch * .8); g.rotate(-ea);
      cut(g, '#d9722b', poly([[-12, 0], [14, 0], [0, -44]]), 3); cut(g, '#4a2a1a', poly([[-5, 0], [7, 0], [0, -26]]), 0); g.restore(); }
    const er = 5 + o.wide * 5;
    g.fillStyle = '#fff'; g.beginPath(); g.arc(108, -92 + crouch * .8, er + 2, 0, TAU); g.fill();
    g.fillStyle = '#2a1a18'; g.beginPath(); g.arc(110, -92 + crouch * .8, er * .6, 0, TAU); g.fill();
    g.restore();
  };

  const grassRow = (g, t, y, n, h, cols, seed, x0 = -300, x1 = W + 300) => {                      // papercut grass blades
    for (let i = 0; i < n; i++) {
      const x = lerp(x0, x1, FK.hash(i, seed)), hh = h * (.6 + .6 * FK.hash(i, seed + 1)), sw = FK.noise(x / 200 + t * .5, i, seed) * 14;
      cut(g, cols[i % cols.length], poly([[x - 9, y], [x + 9, y], [x + sw, y - hh]]), 3);
    }
  };

  const bg = (g, cam, t, o) => {
    const sky = g.createLinearGradient(0, 0, 0, 760); sky.addColorStop(0, '#2c2150'); sky.addColorStop(.55, '#7a4a78'); sky.addColorStop(1, '#e8905a');
    g.fillStyle = sky; g.fillRect(0, 0, W, H);
    cam.layer(.05, g => { cut(g, '#f6e6b8', ell(1500, 230, 70, 70), 0);
      for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(255,245,210,.8)'; g.fillRect(FK.hash(i, 3) * 2200 - 150, FK.hash(i, 4) * 420, 3, 3); } });
    cam.layer(.2, g => { cut(g, '#5a3a68', poly([[-500, 780], [-500, 600], [-100, 520], [300, 610], [700, 500], [1200, 620], [1650, 540], [2100, 600], [2500, 640], [2500, 780]]), 0); });
    cam.layer(.4, g => { cut(g, '#432a52', poly([[-500, 820], [-500, 680], [100, 640], [600, 720], [1100, 650], [1700, 730], [2300, 660], [2500, 700], [2500, 820]]), 4); });
    cam.layer(.7, g => {                                                                          // the crooked fence
      const post = [[200, 8], [520, -6], [840, 12], [1160, -10], [1480, 6], [1800, -12], [2100, 9]];
      for (const [px, ang] of post) { g.save(); g.translate(px, 830); g.rotate(ang * .012);
        cut(g, '#7a5a48', poly([[-14, 0], [14, 0], [12, -170], [-12, -176]]), 4); g.restore(); }
      for (const ry of [-120, -60]) cut(g, '#8a6a54', poly([[150, 830 + ry - 8], [2150, 830 + ry - 18], [2150, 830 + ry - 4], [150, 830 + ry + 8]]), 4);
    });
    cam.layer(1, g => {
      cut(g, '#3a3a2e', poly([[-600, 840], [200, 826], [900, 846], [1500, 830], [2600, 842], [2600, 1200], [-600, 1200]]), 0);
      cut(g, '#4b5a38', poly([[-600, 890], [400, 872], [1100, 892], [1800, 874], [2600, 888], [2600, 1200], [-600, 1200]]), -6);
      grassRow(g, t, 880, 70, 120, ['#566a3c', '#6a7c44', '#3f5230'], 21);
      o.mid(g);
      grassRow(g, t, 1000, 60, 190, ['#3f5230', '#566a3c', '#2c3d26'], 5);
    });
  };

  const SPLINE = (pts, t) => { const f = FK.spline(pts, t); return f; };
  const scenes = {
    s1(g, t, u, FK) {
      const cam = FK.camera(g, { x: lerp(900, 1020, ease.inOut(u)), y: 540, zoom: 1.02, t });
      let J;
      bg(g, cam, t, { mid: g => { stump(g, BX, SEAT); J = boy(g, BX, SEAT, t, { lid: 0, smile: .3, laugh: 0 });
        firefly(g, J.jx + Math.sin(t * 1.3) * 8, J.jy + Math.sin(t * 2.1) * 10, t, 0); } });
    },
    s2(g, t, u, FK) {
      const cam = FK.camera(g, { x: lerp(780, 860, ease.inOut(u)), y: lerp(640, 560, ease.inOut(u)), zoom: lerp(1.35, 1.5, ease.inOut(u)), t });
      const lid = FK.prog(t, .6, 1.4, 'out'), sm = FK.prog(t, 2.2, 3.4);
      bg(g, cam, t, { mid: g => { stump(g, BX, SEAT);
        const J = boy(g, BX, SEAT, t, { lid, smile: sm, laugh: 0 });
        let p;
        if (t < 1.3) p = [J.jx + Math.sin(t * 1.3) * 8, J.jy + Math.sin(t * 2.1) * 10];
        else { const q = FK.spline([[0, J.jx, J.jy], [1, J.jx + 40, J.rim[1] - 90], [2.2, 980, 560], [3.5, 1240, 470], [4.8, 1420, 440]], (t - 1.3) / 3.5 * 4.8 * 1);
          p = [q[0], q[1] + Math.sin(t * 3) * 14]; }
        firefly(g, p[0], p[1], t, t > 1.3 ? 1 : 0); } });
    },
    s3(g, t, u, FK) {
      const cam = FK.camera(g, { x: lerp(1250, 1000, ease.inOut(u)), y: 600, zoom: 1.25, t });
      const fx = lerp(1900, 1250, ease.inOut(FK.prog(t, .2, 4.4)));
      bg(g, cam, t, { mid: g => {
        fox(g, fx, GY, t, { pose: 'creep', ears: 0, wide: 0 });
        firefly(g, 640 + Math.sin(t * 1.1) * 40, 430 + Math.sin(t * 1.9) * 24, t, 1);
        grassRow(g, t, 905, 50, 200, ['#566a3c', '#3f5230', '#6a7c44'], 33, 1050, 2300); } });
    },
    s4(g, t, u, FK) {
      const cam = FK.camera(g, { x: 1000, y: 690, zoom: lerp(1.7, 1.55, ease.out(u)), t });
      const lp = FK.prog(t, 1.2, 2.0), ln = FK.prog(t, 2.0, 2.4);
      const crouch = FK.prog(t, .2, 1.1);
      const x = lerp(1350, 940, ease.inOut(lp)), arc = Math.sin(lp * Math.PI) * 250;
      const pose = lp > 0 && lp < 1 ? 'pounce' : (t < 1.2 ? 'creep' : 'creep');
      const startled = FK.prog(t, 2.3, 2.6);
      bg(g, cam, t, { mid: g => {
        fox(g, x, GY - arc, t, { pose: lp > 0 && lp < 1 ? 'pounce' : (t < 1.2 ? 'creep' : 'creep'), ears: startled, wide: startled, pk: FK.clamp(lp * 5), rot: lp > 0 && lp < 1 ? .35 * FK.clamp(lp * 5) - lp * .3 : (lp >= 1 ? .1 * (1 - ln) : 0) });
        const fp = t < 1.9 ? [980 + Math.sin(t * 1.4) * 20, 520 + Math.sin(t * 2.2) * 16]
          : FK.spline([[0, 980, 520], [1, 760, 430], [2, 560, 360], [3, 420, 300]], (t - 1.9) * 1.6);
        firefly(g, fp[0], fp[1], t, 1); } });
    },
    s5(g, t, u, FK) {
      const cam = FK.camera(g, { x: lerp(1000, 940, ease.inOut(u)), y: 540, zoom: 1.08, t });
      const lg = FK.prog(t, 1.8, 2.6);
      bg(g, cam, t, { mid: g => {
        stump(g, BX, SEAT);
        const J = boy(g, BX, SEAT, t, { lid: 0, smile: 1, laugh: lg });
        fox(g, 1010, GY, t, { pose: 'sit', ears: 0, wide: 0 });
        const land = FK.prog(t, .2, 2.0, 'out');
        const fp = t < 2.0 ? FK.spline([[0, 1420, 380], [1, 1150, 560], [2, J.rim[0], J.rim[1] - 10]], land * 2)
          : [J.rim[0], J.rim[1] - 10];
        firefly(g, fp[0], fp[1] + (t < 2.0 ? Math.sin(t * 4) * 10 : 0), t, t < 2.0 ? 1 : 0); } });
    },
  };
  for (const id of Object.keys(scenes)) FK.shot({ id, assets: [], draw(g, t, u, FK) {
    scenes[id](g, t, u, FK); FK.grade(g, [{ mode: 'multiply', c: '#d9c8e8', a: .35 }]); FK.vignette(g, .4, .5); } });
})();
