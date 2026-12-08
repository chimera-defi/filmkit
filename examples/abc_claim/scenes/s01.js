// s01.js: A master key for number theory? (0-3 s)
// Frame 0 strongest picture: huge a + b = c tiles already on screen at t=0, thumping one after another with squash,
// and a big crisp key shape whose bow sits behind "=" swinging smoothly in.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';

  function drawKey(g, K, cx, cy, rot) {
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);

    // Hard offset shadow for the whole key
    const drawShape = (ox, oy, col, accent) => {
      g.save();
      g.translate(ox, oy);
      // Shaft extending down-left from bow
      K.line(g, -118, 0, -520, 0, 34, col);
      // Collar rings near bow
      K.line(g, -148, -34, -148, 34, 22, col);
      K.line(g, -182, -24, -182, 24, 14, accent);
      // Key teeth (bit) near tip
      K.line(g, -430, 6, -430, 102, 28, col);
      K.line(g, -490, 6, -490, 126, 30, col);
      K.line(g, -490, 78, -430, 78, 22, col);
      // Circular bow
      K.ring(g, 0, 0, 134, 34, col, 1);
      K.ring(g, 0, 0, 102, 10, accent, 1);
      g.restore();
    };

    drawShape(12, 16, 'rgba(0,0,0,0.48)', 'rgba(0,0,0,0.48)');
    drawShape(0, 0, K.C.brass, K.C.bone);

    g.restore();
  }

  function thump(t, t0, dur) {
    if (t < t0 || t > t0 + dur) return { sx: 1, sy: 1, dy: 0 };
    const u = (t - t0) / dur;
    const env = Math.sin(u * Math.PI);
    const wave = Math.sin(u * Math.PI * 2.5);
    return {
      sx: 1 + 0.14 * env * wave,
      sy: 1 - 0.14 * env * wave,
      dy: -28 * env * (1 - u * 0.4),
    };
  }

  window.SCENES.s01 = function (g, t, K) {
    const cy = 485;
    const bowX = 688, bowY = cy;

    // Big key swinging smoothly in behind "="
    const swingIn = FK.prog(t, 0.0, 1.35, 'outBack');
    const idleSway = Math.sin(t * 2.2) * 0.035;
    const keyRot = FK.lerp(-0.92, -0.54, swingIn) + idleSway;
    drawKey(g, K, bowX, bowY, keyRot);

    // Crisp orbiting spark dots near the key bow
    for (let i = 0; i < 4; i++) {
      const a = i * 1.57 + t * 0.95;
      const r = 175 + 18 * Math.sin(t * 2.5 + i * 2);
      K.dot(g, bowX + Math.cos(a) * r, bowY + Math.sin(a) * r * 0.88, 10 + 3 * Math.sin(t * 4 + i), i % 2 ? K.C.mustard : K.C.orange);
    }

    // '+' and '=' marks
    const opBob = Math.sin(t * 2.8) * 5;
    K.txt(g, '+', 338, cy + 68 + opBob, 180, K.C.white, { f: MONO });
    K.txt(g, '=', bowX, bowY + 68 - opBob * 0.8, 190, K.C.white, { f: MONO });

    // Three stamped die-cut tiles: a, b, c — ALREADY on screen at t=0
    const tiles = [
      { ch: 'a', x: 175, col: K.C.orange, tc: K.C.ink, t0: 0.22, rot: -0.04 },
      { ch: 'b', x: 500, col: K.C.cobalt, tc: K.C.white, t0: 0.72, rot: 0.03 },
      { ch: 'c', x: 895, col: K.C.oxblood, tc: K.C.white, t0: 1.22, rot: -0.025 },
    ];

    for (let i = 0; i < tiles.length; i++) {
      const tl = tiles[i];
      const th = thump(t, tl.t0, 0.62);
      const breath = Math.sin(t * 2.5 + i * 1.3) * 6;
      const breatheSc = 1 + 0.018 * Math.sin(t * 2.5 + i * 1.3);

      g.save();
      g.translate(tl.x, cy + th.dy + breath);
      g.rotate(tl.rot + Math.sin(t * 1.9 + i) * 0.016);
      g.scale(th.sx * breatheSc, th.sy * breatheSc);

      K.card(g, 0, 0, 178, 250, tl.col, { border: 14, r: 24 });
      K.txt(g, tl.ch, 0, 76, 224, tl.tc, { f: MONO, sh: false });

      g.restore();
    }
  };
})();
