// Weather helpers shared by shots F and G: scratch layers with a clear halo punched around the lantern,
// storm wall, bolt, tint. Pure in t (no state between frames except the cached scratch canvases).
(() => {
  const FK = window.FK, S = {};
  const WX = FK.WX = {};
  // draw fn(lg) into a cleared scratch layer, punch holes [[x, y, r], ...] (clear to 1.0 r, feathered out to 1.45 r), composite on g
  WX.layer = (g, name, mode, alpha, holes, fn) => {
    const { width: cw, height: ch } = g.canvas;
    let c = S[name]; if (!c || c.width !== cw || c.height !== ch) c = S[name] = FK.mk(cw, ch);
    const lg = c.getContext('2d'), m = g.getTransform();
    lg.setTransform(1, 0, 0, 1, 0, 0); lg.clearRect(0, 0, cw, ch); lg.setTransform(m);
    lg.save(); fn(lg); lg.restore();
    lg.save(); lg.globalCompositeOperation = 'destination-out';
    for (const [x, y, r] of holes) {
      const gr = lg.createRadialGradient(x, y, 0, x, y, r * 1.45);
      gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1 / 1.45, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
      lg.fillStyle = gr; lg.fillRect(x - r * 1.45, y - r * 1.45, r * 2.9, r * 2.9);
    }
    lg.restore();
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = mode; g.globalAlpha = alpha; g.drawImage(c, 0, 0); g.restore();
  };
  // multiply tint of colour c at strength a over the whole frame (the lantern halo stays untinted)
  WX.tint = (g, c, a, holes) => WX.layer(g, 'tint', 'multiply', 1, holes, lg => {
    const v = FK.rgb(c).map(x => Math.round(255 + (x - 255) * a)); lg.fillStyle = `rgb(${v})`; lg.fillRect(0, 0, FK.W, FK.H);
  });
  // torn-paper storm wall hanging from the top edge: k 0..1 is how far down it has crept (k 1 = 0.34 H); t drifts the edge sideways
  WX.wall = (g, t, k, holes) => WX.layer(g, 'wall', 'source-over', 1, holes, lg => {
    const W = FK.W, H = FK.H;
    for (const [i, col, a, dy, sp] of [[0, '#3a4c66', 0.92, 70, 14], [1, '#273650', 0.96, 0, 22], [2, '#1c2740', 0.98, -60, 34]]) {
      const base = Math.max(0, k * H * 0.34 + dy * k) , pts = [[-40, -40], [W + 40, -40]];
      for (let x = W + 40; x >= -40; x -= 54) {
        const xs = x + t * sp, bump = FK.noise(xs * 0.011, i * 7.3, 11) * 46 + FK.noise(xs * 0.035, i * 3.1, 5) * 14;
        pts.push([x, base + bump]);
      }
      const prev = lg.globalAlpha; lg.globalAlpha = a; PAPER.sheet(lg, pts, col, { seed: 40 + i, amp: 1.2, step: 30, fibre: 0.12, shadow: i ? { dx: 0, dy: 14, blur: 22, c: 'rgba(6,10,20,0.35)' } : null });
      lg.globalAlpha = prev;
    }
  });
  // jagged cut-paper bolt from (x, 0) down to y1; a 0..1 brightness
  WX.bolt = (g, x, y1, seed, a) => {
    if (a <= 0.01) return;
    const pts = []; let px = x;
    for (let i = 0, y = -10; y < y1; i++, y += 42 + FK.hash(i, seed) * 46) { px += (FK.hash(i, seed + 1) - 0.5) * 120; pts.push([px, y]); }
    g.save(); g.globalCompositeOperation = 'screen';
    for (const [w, col, al] of [[22, '#7f9bff', 0.4], [9, '#cfe0ff', 0.8], [3.5, '#ffffff', 1]]) {
      g.globalAlpha = a * al; g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round'; g.lineCap = 'round';
      g.beginPath(); pts.forEach(([X, Y], i) => (i ? g.lineTo(X, Y) : g.moveTo(X, Y))); g.stroke();
    }
    g.restore();
  };
  // lantern screen position + visual radius from the hand-checked track: take id, source frame n, plate P (from FK.clip), source-px radius
  WX.lantern = (take, n, P, rScale = 1) => {
    const tr = FK.TRACK[take], p = tr[Math.min(tr.length - 1, n)], [x, y] = P.pt(p[0], p[1]);
    return [x, y, p[2] * P.s * rScale];
  };
})();
