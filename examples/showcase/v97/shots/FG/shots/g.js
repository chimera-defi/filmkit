// Shot G (8.0 s): c3a whole at 1.15x (4.4 s) then c3b 0.4-4.0 s; full storm. Rain n 90 angle 0.35, rooftop strips at depth 1:2:4,
// lightning on the beat (film-time cues in LIGHT below; G starts at film 23.6 s, 96 bpm = 0.625 s), clear halo round the lantern.
(() => {
  const W = FK.W, H = FK.H, WX = FK.WX, T0 = 23.6, BEAT = 0.625;
  // flash cue times in film seconds (each lands on a beat; thunder = cue + 6 frames = +0.25 s)
  const CUES = [24.375, 26.25, 27.5, 28.75, 29.375, 30.0, 30.625, 31.25];
  FK.GCUES = CUES;
  const GULLS = [[0.0, 120, 2.2], [0.2, 190, 1.8], [0.4, 255, 1.5]];   // [start s (local), y, scale]; each crosses right to left in 1.1 s
  const cache = {};
  const strip = (id, seed, len, sc, y0, col) => { // rooftop silhouettes pre-drawn once into a wide strip canvas (screen height H)
    if (cache[id]) return cache[id];
    const c = cache[id] = FK.mk(len, H), x = c.getContext('2d');
    x.save(); x.scale(sc, sc); PAPER.rooftops(x, -100, len / sc + 100, y0 / sc, seed); x.restore();
    x.globalCompositeOperation = 'source-atop'; x.fillStyle = col; x.fillRect(0, 0, len, H);   // flat dark paper silhouette
    return c;
  };
  FK.shot({ id: 'G', assets: ['c3a', 'c3b'], draw(g, t) {
    let P, take;
    if (t < 4.4) { take = 'c3a'; P = FK.clip(g, 'c3a', t, { rate: 24 * 1.15, zoom: 1.0 }); }
    else { take = 'c3b'; P = FK.clip(g, 'c3b', t - 4.4, { from: 10, rate: 19.4, zoom: 1.0, fx: 0.5, fy: 0.5 }); }
    const lan = WX.lantern(take, P.n, P, take === 'c3b' ? 1.0 : 1.5), holes = [lan];
    const F = T0 + t;                                       // film time
    // lightning: 2 frames at full, then a 4-frame decay; the lantern halo is not lit by it
    let fl = 0, bolt = 0, bx = 0, bs = 0;
    CUES.forEach((c, i) => {
      const d = (F - c) * 24;
      if (d >= 0 && d < 6) { const v = d < 2 ? 1 : 1 - (d - 2) / 4; if (v > fl) { fl = v; bolt = d < 2 ? 1 : 0; bx = 120 + FK.hash(i, 77) * 800; bs = 90 + i; } }
    });
    // storm darkness between flashes (lantern halo untinted)
    WX.tint(g, '#4f5f8a', 0.30, holes);
    // rooftop strips racing leftward at depth 1 : 2 : 4 (far, mid, near); also under the rain
    const v = 140, LEN = 6400;
    WX.layer(g, 'roof', 'source-over', 1, holes, lg => {
      for (const [d, id, seed, sc, y0, col, al] of [[1, 'far', 300, 0.45, H + 10, '#1d2b45', 0.6], [2, 'mid', 351, 0.7, H + 60, '#141f36', 0.85], [4, 'near', 402, 0.95, H + 150, '#0b1222', 1]]) {
        const c = strip(id, seed, LEN, sc, y0, col), off = t * v * d;
        lg.globalAlpha = al; lg.drawImage(c, -off, 0);
      }
    });
    // gulls fleeing across the roofs for the first 1.5 s of G (paper-theatre gull silhouettes; local-time cues GULLS)
    if (t < 1.6) GULLS.forEach(([t0, y, sc], i) => {
      const q = (t - t0) / 1.1; if (q < 0 || q > 1) return;
      PAPER.gull(g, FK.lerp(W + 160, -200, q), y + 40 * Math.sin(q * 3 + i), t * 3.2, { s: sc, col: '#0d1424', colHi: '#1a2236', alpha: 0.95, bank: 0.06, wingPhase: i * 1.7 });
    });
    // rain: n 90, angle 0.35, slivers wide enough for a phone; halo clear
    WX.layer(g, 'rain', 'source-over', 1, holes, lg => PAPER.rain(lg, t, { n: 90, w: [4, 8], len: [70, 150], alpha: 0.8, speed: 1500, angle: 0.35, seed: 700 }));
    // flash + bolt
    if (fl > 0) {
      WX.layer(g, 'flash', 'screen', 0.3 * fl, holes, lg => { lg.fillStyle = '#b7c8f5'; lg.fillRect(0, 0, W, H); });
      WX.bolt(g, bx, 520, bs, bolt * 0.9 + fl * 0.1);
    }
  } });
})();
