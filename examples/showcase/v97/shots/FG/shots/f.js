// Shot F (7.0 s): Mia bolts off the porch (c2a 3.0-5.0 s), the bridge wide (c2b 0-2.5 s), then fox and lantern (c2b 2.5-5.0 s, punch-in <= 1.4x).
// Weather over the take: paper-theatre rain (n 25) fading in, rain rings pinned to the stream, low fog, storm wall creeping down, cool tint.
(() => {
  const W = FK.W, H = FK.H, WX = FK.WX;
  FK.shot({ id: 'F', assets: ['c2a', 'c2b'], draw(g, t) {
    const k = FK.clamp(t / 7);
    let P, take, ct, N;
    if (t < 2.0) { take = 'c2a'; ct = t; P = FK.clip(g, 'c2a', t, { from: 72, zoom: 1.04 + 0.03 * k, fx: 0.5, fy: 0.5 }); }
    else if (t < 4.5) {                                    // bridge wide, slow lateral drift (zoom 1.1, window slides right to left)
      ct = t - 2; take = 'c2b';
      P = FK.clip(g, 'c2b', ct, { zoom: 1.1, fx: FK.lerp(0.62, 0.38, ct / 2.5), fy: 0.5 });
    } else {                                               // punch in on fox + lantern: snap 1.1 -> 1.4 in 0.5 s, then hold with a creep
      ct = t - 2; take = 'c2b';
      const z = 1.1 + 0.3 * FK.ease.inOut(FK.clamp((t - 4.5) / 0.5)), n = Math.round(ct * 24), tr = FK.TRACK.c2b[Math.min(120, n)];
      const e = FK.ease.inOut(FK.clamp((t - 4.5) / 0.5)), wideFx = FK.lerp(0.62, 0.38, 1);
      P = FK.clip(g, 'c2b', ct, { zoom: z, fx: FK.lerp(wideFx, (tr[0] - 90) / 856, e), fy: FK.lerp(0.5, (tr[1] - 30) / 1072, e) });
    }
    N = P.n - (take === 'c2a' ? 72 : 0);
    const lan = take === 'c2b' ? WX.lantern('c2b', P.n, P, 1.3) : null, holes = lan ? [lan] : [];
    // storm: tint and wall grow; the lantern halo is left untouched
    WX.tint(g, '#5e6f99', 0.10 + 0.32 * k, holes);
    WX.wall(g, t, 0.04 + 0.5 * k, holes);
    // fog low on the stream (pinned to the plate while the stream is in shot)
    if (take === 'c2b') {
      const [, sy] = P.pt(0, 880); FK.haze(g, { y: sy, h: 170 * P.s, c: '#c9d6e8', a: 0.12 + 0.22 * k, t });
    }
    // rain rings on the stream, pinned to the plate (image px)
    if (take === 'c2b') {
      g.save(); g.translate(P.x, P.y); g.scale(P.s, P.s); g.beginPath(); g.rect(0, 740, 480, 300); g.clip();
      PAPER.rainRings(g, 20, 460, 790, 220, t, { n: 12, period: 1.1, rMax: 26, alpha: 0.35 + 0.4 * k }); g.restore();
    }
    // paper-theatre rain, thicker slivers so it reads at 390 px; halo around the lantern kept clear
    const ra = FK.ease.out(FK.clamp(t / 1.6));
    WX.layer(g, 'rain', 'source-over', 1, holes, lg => PAPER.rain(lg, t, { n: 25, w: [4, 7], len: [60, 120], alpha: 0.78 * ra, speed: 1300, angle: 0.21 }));
    // last 0.8 s: the lantern glow becomes one clear bright dot (first ink dot of the map)
    const gk = FK.ease.inOut(FK.clamp((t - 6.2) / 0.8));
    if (lan && gk > 0) {
      const [x, y, r] = lan, gr = g.createRadialGradient(x, y, 0, x, y, r * 2.4);
      gr.addColorStop(0, 'rgba(255,248,214,1)'); gr.addColorStop(0.25, 'rgba(255,214,120,0.9)'); gr.addColorStop(1, 'rgba(255,150,40,0)');
      g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = gk; g.fillStyle = gr; g.fillRect(x - r * 2.4, y - r * 2.4, r * 4.8, r * 4.8); g.restore();
    }
  } });
})();
