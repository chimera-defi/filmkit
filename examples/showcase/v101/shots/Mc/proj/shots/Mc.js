// Shot M_c (7 s): layered paper-cut shadow theatre. Fox and girl chase round (3 laps), settle and sit; credits 2-3 lines at a time over the paper.
FK.shot({id: 'Mc', assets: ['girl', 'fox', 'sit_girl', 'sit_fox'], draw(g, t, u, FK) {
  const W = FK.W, H = FK.H, TAU = Math.PI * 2, K = FK.puppet, TH = window.THEATRE;
  TH.back(g, t);
  // ---- figures (plane between ground and grass)
  const ring = { cx: 540, cy: 790, rx: 340, ry: 120 }, OM = 1.82, TS = 1.65;     // 3 laps in 1.65 s
  const decay = 0.2, phi = tt => tt <= TS ? OM * tt : OM * TS + OM * decay * (1 - Math.exp(-(tt - TS) / decay));
  const swap = FK.prog(t, 1.05, 1.35, 'inOut'), gap = 0.2 - 0.4 * swap;        // laps 1-2 fox leads, lap 3 the girl leads
  const e = FK.prog(t, 1.6, 2.5, 'inOut'), SIT = 2.55;
  const fox = { phi: -0.12 + phi(t), tx: 390, s0: 1.0, s1: 0.62, img: 'fox' };
  const girl = { phi: -0.12 + phi(t) - gap, tx: 700, s0: 0.62, s1: 0.5, img: 'girl' };
  const place = f => {
    const a = TAU * f.phi, z = Math.cos(a), sg = FK.clamp(z * 5, -1, 1), rs = 0.82 + 0.18 * z;
    const x0 = ring.cx + ring.rx * Math.sin(a), y0 = ring.cy + ring.ry * z + 150;
    return { x: FK.lerp(x0, f.tx, e), y: FK.lerp(y0, 1290, e), s: FK.lerp(f.s0 * rs, f.s1, e), z, sg: e > 0.5 ? 1 : sg, back: z < 0 ? 0.7 : 1 };
  };
  const drawRun = (f, P) => {
    const p = place(f), w = FK.rig.walk(f.phi, { n: 4, stride: 0.667, s: 1, bob: 6 });
    if (Math.abs(p.sg) < 0.06) return;
    g.save(); g.globalAlpha *= FK.lerp(p.back, 1, e);
    FK.sprite(g, f.img, p.x + P.dx, p.y + P.dy - w.bob * p.s, { sx: p.s * Math.abs(p.sg), sy: p.s, flip: p.sg < 0, frame: w.frame, tint: { c: P.c, a: 1, mode: 'source-atop' }, rim: P.rim });
    g.restore();
  };
  const drawSit = P => {
    const d = t - SIT, k = 1 + 0.07 * Math.exp(-d * 9) * Math.cos(d * 38), live = FK.prog(d, 0.2, 0.9, 'inOut');
    const fx0 = 390 + P.dx, gx0 = 700 + P.dx, gy = 1290 + P.dy, sf = 0.62, sgl = 0.5, tint = { c: P.c, a: 1, mode: 'source-atop' };
    const flickL = K.flick(t, 1, { every: 1.3, p: 1, dur: 0.42 }), flickR = K.flick(t, 4, { every: 1.7, p: 1, dur: 0.42 });
    const tip = FK.keys([[0, 0], [3.5, 0], [4.0, 0.087, 'inOut'], [5.3, 0.087], [5.9, 0.02, 'inOut'], [7, 0.02]], t);
    const fo = ([x, y]) => [x - 121, y - 611], go = ([x, y]) => [x - 557, y - 417], Q = (f, pts) => pts.map(f);
    const hdF = Q(fo, [[222, 596], [384, 596], [388, 766], [222, 766]]), hdFe = Q(fo, [[230, 604], [378, 604], [380, 752], [230, 752]]);
    const eL = Q(fo, [[232, 690], [236, 622], [250, 610], [296, 660], [296, 700]]), eLe = Q(fo, [[240, 660], [244, 626], [252, 614], [292, 655], [292, 668]]);
    const eR = Q(fo, [[316, 700], [320, 645], [358, 622], [372, 640], [372, 700]]), eRe = Q(fo, [[322, 668], [324, 648], [358, 626], [368, 642], [368, 668]]);
    const tb = Q(fo, [[236, 1030], [380, 1012], [384, 1175], [236, 1175]]), tbe = Q(fo, [[262, 1044], [376, 1026], [376, 1170], [262, 1170]]);
    const tt = Q(fo, [[366, 1000], [482, 1000], [482, 1175], [366, 1175]]), tte = Q(fo, [[380, 1020], [480, 1020], [480, 1170], [380, 1170]]);
    const sw = Math.sin(TAU * (t - SIT) / 2.4) * live;
    g.save(); g.translate(fx0, gy); g.scale(k, 2 - k); g.translate(-fx0, -gy);
    K.part(g, 'sit_fox', fx0, gy, { s: sf, tint }, [
      { poly: hdF, erase: hdFe, pivot: fo([300, 750]), rot: 0.05 * Math.sin(TAU * (t - SIT) / 3.1 + 0.6) * live },
      { poly: eL, erase: eLe, pivot: fo([268, 668]), rot: 0.085 * flickL * live, of: 0 },
      { poly: eR, erase: eRe, pivot: fo([344, 676]), rot: 0.085 * flickR * live, of: 0 },
      { poly: tb, erase: tbe, pivot: fo([236, 1100]), rot: 0.06 * sw },
      { poly: tt, erase: tte, pivot: fo([380, 1100]), rot: 0.085 * Math.sin(TAU * (t - SIT) / 2.4 - 1.1) * live, of: 3 },
    ]);
    g.restore();
    const hd = Q(go, [[708, 405], [962, 405], [962, 650], [708, 650]]), hde = Q(go, [[714, 400], [958, 400], [958, 630], [714, 630]]);
    const bd = Q(go, [[550, 628], [1075, 628], [1075, 1100], [550, 1100]]), bde = Q(go, [[556, 632], [1070, 632], [1070, 1095], [556, 1095]]);
    g.save(); g.translate(gx0, gy); g.scale(k, 2 - k); g.translate(-gx0, -gy);
    K.part(g, 'sit_girl', gx0, gy, { s: sgl, tint }, [
      { poly: bd, erase: bde, pivot: go([850, 1050]), rot: 0.035 * Math.sin(TAU * (t - SIT) / 2.6) * live },
      { poly: hd, erase: hde, pivot: go([835, 640]), rot: tip * live, of: 0 },
    ]);
    g.restore();
  };
  const passes = [
    { c: '#5b2a06', dx: 12, dy: 16, a: 0.4, blur: 7 },                                // soft shadow on the sheet
    { c: '#ffe2a0', dx: -2.5, dy: -2.5, a: 0.7, blur: 0 },                            // lit paper edge
    { c: '#120a05', dx: 0, dy: 0, a: 1, blur: 0, rim: { dx: -1, dy: -1, k: 2, c: '#ffd890', a: 0.25 } },
  ];
  g.save(); g.translate(TH.sway(t) * 0.7, 0);
  passes.forEach(P => {
    g.save(); g.globalAlpha = P.a; if (P.blur) g.filter = `blur(${P.blur}px)`;
    if (t < SIT) [fox, girl].map(f => [f, place(f).z]).sort((a, b) => a[1] - b[1]).forEach(([f]) => drawRun(f, P)); else drawSit(P);
    g.restore();
  });
  g.restore();
  TH.front(g, t);
  // ---- credits: cut-paper lettering, 2-3 lines at a time, centred in the upper sky (figures sit below y 950)
  const L = window.CREDITS || [], groups = [[0, 3, 0.5, 2.7], [3, 6, 2.8, 5.0], [6, 9, 5.1, 7.3], [9, 12, 7.4, 9.95]];
  const fs = 60, lh = 84, y0 = 262;
  g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  groups.forEach(([a, b, t0, t1]) => {
    const n = Math.min(b, L.length) - a; if (n <= 0 || t < t0 || t > t1) return;
    const base = y0 + (3 - n) * lh * 0.5;
    for (let i = 0; i < n; i++) {
      const o = t0 + i * 0.12, al = Math.min(FK.prog(t, o, o + 0.35, 'out'), 1 - FK.prog(t, t1 - 0.3, t1, 'in'));
      if (al <= 0) continue;
      const s = L[a + i]; let size = fs; g.font = `700 ${size}px "Liberation Sans Narrow", "Arial Narrow", sans-serif`;
      while (g.measureText(s).width > 700 && size > 46) { size -= 1; g.font = `700 ${size}px "Liberation Sans Narrow", "Arial Narrow", sans-serif`; }
      const x = 540 + 8 * Math.sin(t * 0.9 + 2) * 0.7, y = base + i * lh + (1 - al) * 12;
      g.save(); g.globalAlpha = al;
      g.save(); g.filter = 'blur(5px)'; g.fillStyle = 'rgba(91,42,6,.45)'; g.fillText(s, x + 7, y + 10); g.restore();
      g.fillStyle = 'rgba(255,230,160,.8)'; g.fillText(s, x - 2, y - 2);
      g.fillStyle = '#120a05'; g.fillText(s, x, y); g.restore();
    }
  });
}});
