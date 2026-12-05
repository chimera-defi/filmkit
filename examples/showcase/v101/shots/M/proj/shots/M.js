// Shot M (6 s): shadow play on lit paper (0-1.5 s, three laps), then the credits card over it while the figures settle and sit.
FK.shot({id: 'M', assets: ['girl', 'fox', 'sit_girl', 'sit_fox'], draw(g, t, u, FK) {
  const W = FK.W, H = FK.H, TAU = Math.PI * 2, D = Math.PI / 180, ease = FK.ease;
  const INK = '#120a05';
  // --- lit paper screen: warm glow, soft fibre blotches, bamboo ribs, amber bands top and bottom
  const fl = 0.97 + 0.03 * FK.noise(t * 3, 0, 4);
  g.fillStyle = '#e9b96a'; g.fillRect(0, 0, W, H);
  let gr = g.createRadialGradient(W / 2, H * 0.46, 40, W / 2, H * 0.46, 960);
  gr.addColorStop(0, `rgba(255,243,196,${fl})`); gr.addColorStop(0.55, 'rgba(250,214,140,.95)'); gr.addColorStop(1, 'rgba(214,150,70,1)');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 46; i++) { // fibre blotches
    const x = FK.hash(i, 3) * W, y = FK.hash(i, 9) * H, r = 60 + FK.hash(i, 5) * 160;
    const b = g.createRadialGradient(x, y, 0, x, y, r); b.addColorStop(0, i % 2 ? 'rgba(255,250,215,.10)' : 'rgba(190,120,50,.07)'); b.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = b; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  g.fillStyle = 'rgba(150,80,20,.16)';
  for (let x = 90; x < W; x += 180) g.fillRect(x - 2, 0, 4, H);
  g.fillStyle = 'rgba(150,80,20,.30)'; g.fillRect(0, 0, W, 34); g.fillRect(0, H - 34, W, 34);
  // --- figures
  const K = FK.puppet;
  const ring = { cx: 540, cy: 640, rx: 350, ry: 170 }, OM = 2, TS = 1.5;      // 2 turns/s, 3 laps in 1.5 s
  const decay = 0.18, extra = tt => OM * decay * (1 - Math.exp(-(tt - TS) / decay));
  const phi = tt => tt <= TS ? OM * tt : OM * TS + extra(tt);
  const swap = FK.prog(t, 1.0, 1.3, 'inOut');                                  // lap 3: the chaser changes
  const gap = 0.2 - 0.4 * swap;                                                 // girl angle = fox angle - gap
  const e = FK.prog(t, 1.35, 2.25, 'inOut');                                    // the ring settles to the sitting spots
  const fox = { phi: -0.12 + phi(t), tx: 410, s0: 1.05, s1: 0.5, img: 'fox' };
  const girl = { phi: -0.12 + phi(t) - gap, tx: 650, s0: 0.95, s1: 0.31, img: 'girl' };
  const place = f => {
    const a = TAU * f.phi, z = Math.cos(a), sg = FK.clamp(z * 5, -1, 1);
    const rs = 0.8 + 0.2 * z, x0 = ring.cx + ring.rx * Math.sin(a), y0 = ring.cy + ring.ry * z + 160;
    return { x: FK.lerp(x0, f.tx, e), y: FK.lerp(y0, 1335, e), s: FK.lerp(f.s0 * rs, f.s1, e), z, sg: e > 0.5 ? 1 : sg, back: z < 0 ? 0.55 : 1 };
  };
  const SIT = 2.3;
  const drawRun = f => {
    const p = place(f), w = FK.rig.walk(f.phi, { n: 4, stride: 0.667, s: 1, bob: 6 });
    if (Math.abs(p.sg) < 0.06) return;
    g.save(); g.globalAlpha = FK.lerp(p.back, 1, e);
    FK.sprite(g, f.img, p.x, p.y - w.bob * p.s, { sx: p.s * Math.abs(p.sg), sy: p.s, flip: p.sg < 0, frame: w.frame, tint: { c: INK, a: 1, mode: 'source-atop' } });
    g.restore();
  };
  if (t < SIT) {
    [fox, girl].map(f => [f, place(f).z]).sort((a, b) => a[1] - b[1]).forEach(([f]) => drawRun(f));
  } else {
    const d = t - SIT, k = 1 + 0.07 * Math.exp(-d * 9) * Math.cos(d * 38);      // a small settle on landing
    const live = FK.prog(d, 0.2, 0.9, 'inOut');                                // the life fades in after the landing
    const fx0 = 410, gx0 = 650, gy = 1335, sf = 0.29, sgl = 0.29;
    const flickL = K.flick(t, 1, { every: 1.3, p: 1, dur: 0.42 }), flickR = K.flick(t, 4, { every: 1.7, p: 1, dur: 0.42 });
    const tail = 0.075 * Math.sin(TAU * (t - SIT) / 2.4) * live;
    const tip = FK.keys([[0, 0], [3.1, 0], [3.6, 0.087, 'inOut'], [4.9, 0.087], [5.5, 0.02, 'inOut'], [6, 0.02]], t);
    // sprite px: fox crop origin (121,611), girl crop origin (557,417) in the r5c still
    const fo = ([x, y]) => [x - 121, y - 611], go = ([x, y]) => [x - 557, y - 417];
    const P = (f, pts) => pts.map(f);
    const hdF = P(fo, [[222, 596], [384, 596], [388, 766], [222, 766]]), hdFe = P(fo, [[230, 604], [378, 604], [380, 752], [230, 752]]);
    const eL = P(fo, [[232, 690], [236, 622], [250, 610], [296, 660], [296, 700]]), eLe = P(fo, [[240, 660], [244, 626], [252, 614], [292, 655], [292, 668]]);
    const eR = P(fo, [[316, 700], [320, 645], [358, 622], [372, 640], [372, 700]]), eRe = P(fo, [[322, 668], [324, 648], [358, 626], [368, 642], [368, 668]]);
    const tb = P(fo, [[236, 1030], [380, 1012], [384, 1175], [236, 1175]]), tbe = P(fo, [[262, 1044], [376, 1026], [376, 1170], [262, 1170]]);
    const tt = P(fo, [[366, 1000], [482, 1000], [482, 1175], [366, 1175]]), tte = P(fo, [[380, 1020], [480, 1020], [480, 1170], [380, 1170]]);
    const sw = Math.sin(TAU * (t - SIT) / 2.4) * live;
    g.save(); g.translate(fx0, gy); g.scale(k, 2 - k); g.translate(-fx0, -gy);
    K.part(g, 'sit_fox', fx0, gy, { s: sf, tint: { c: INK, a: 1, mode: 'source-atop' } }, [
      { poly: hdF, erase: hdFe, pivot: fo([300, 750]), rot: 0.05 * Math.sin(TAU * (t - SIT) / 3.1 + 0.6) * live },
      { poly: eL, erase: eLe, pivot: fo([268, 668]), rot: 0.085 * flickL * live, of: 0 },
      { poly: eR, erase: eRe, pivot: fo([344, 676]), rot: 0.085 * flickR * live, of: 0 },
      { poly: tb, erase: tbe, pivot: fo([236, 1100]), rot: 0.06 * sw },
      { poly: tt, erase: tte, pivot: fo([380, 1100]), rot: 0.085 * Math.sin(TAU * (t - SIT) / 2.4 - 1.1) * live, of: 3 },
    ]);
    g.restore();
    const hd = P(go, [[708, 405], [962, 405], [962, 650], [708, 650]]), hde = P(go, [[714, 400], [958, 400], [958, 630], [714, 630]]);
    const bd = P(go, [[550, 628], [1075, 628], [1075, 1100], [550, 1100]]), bde = P(go, [[556, 632], [1070, 632], [1070, 1095], [556, 1095]]);
    g.save(); g.translate(gx0, gy); g.scale(k, 2 - k); g.translate(-gx0, -gy);
    K.part(g, 'sit_girl', gx0, gy, { s: sgl, tint: { c: INK, a: 1, mode: 'source-atop' } }, [
      { poly: bd, erase: bde, pivot: go([850, 1050]), rot: 0.035 * Math.sin(TAU * (t - SIT) / 2.6) * live },
      { poly: hd, erase: hde, pivot: go([835, 640]), rot: tip * live, of: 0 },
    ]);
    g.restore();
  }
  // --- credits card: two dark windows (video overlaid later) and the lines
  const c = FK.prog(t, 1.5, 2.0, 'out');
  const tiles = [[150, 150, 430, 420], [600, 150, 330, 420]];
  tiles.forEach(([x, y, w, h]) => {
    g.save(); g.globalAlpha = c; g.fillStyle = '#0b0b10'; g.beginPath(); g.roundRect(x, y, w, h, 26); g.fill(); g.restore();
  });
  g.fillStyle = INK; g.font = '700 54px "Liberation Sans Narrow", "Arial Narrow", sans-serif'; g.textBaseline = 'alphabetic';
  (window.CREDITS || []).forEach((s, i) => {
    const a = FK.prog(t, 1.75 + i * 0.1, 2.15 + i * 0.1, 'out');
    g.globalAlpha = a; g.fillText(s, 150, 640 + i * 58 + (1 - a) * 14); g.globalAlpha = 1;
  });
}});
