// e05: rad(9) = 3; 9 = 3 x 3 with the second 3 crossed out and faded, arrow down to rad(9) = 3 (5 s).
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.e05 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, M = 'DejaVu Sans Mono, monospace';
    const p1 = P(-.2, .35, 'outBack'), p2 = P(.25, .75, 'outBack');
    const fade = 1 - .72 * P(1.75, 2.25, 'out3');
    const bob1 = Math.sin(t * 2.2) * 3.5, bob2 = Math.sin(t * 2.2 + 1.4) * 3.5;

    // Step 1: 9 = [3] x [3] at top
    K.txt(g, '9', 200, 278, 110, C.ink, { f: M, a: Math.min(1, p1 * 1.6) });
    K.txt(g, '=', 320, 278, 110, C.ink, { f: M, a: Math.min(1, p1 * 1.6) });
    g.save(); g.translate(490, 240 + bob1); g.scale(p1, p1);
    K.note(g, 0, 0, 152, 152, C.green, { id: 51 });
    K.txt(g, '3', 0, 40, 110, C.ink, { f: M });
    g.restore();

    if (p2 > .01) {
      K.txt(g, '×', 648, 278, 110, C.ink, { f: M, a: Math.min(1, p2) * (.45 + .55 * fade) });
      g.save(); g.globalAlpha = fade; g.translate(805, 240 + bob2 * fade); g.scale(p2, p2);
      K.note(g, 0, 0, 152, 152, C.green, { id: 52 });
      K.txt(g, '3', 0, 40, 110, C.ink, { f: M });
      g.restore();
    }

    // Step 2: pen cross-out over the second 3 tile
    K.cross(g, 805, 240, 88, 12, C.coral, P(1.15, 1.85, 'out3'), 53);

    // Step 3: pen arrow down to big rad(9) = 3 (3 in orange)
    K.arrow(g, 540, 355, 540, 505, 10, C.ink, P(2.2, 2.75, 'out3'), 54);
    const rp = P(2.65, 3.25, 'outBack');
    if (rp > .01) {
      g.save(); g.font = `900 130px ${M}`;
      const w1 = g.measureText('rad(9) = ').width, w2 = g.measureText('3').width, tot = w1 + w2;
      g.restore();
      K.hl(g, 540, 622, tot + 56, 138, C.mustard, P(2.7, 3.3, 'out3'), .5);
      g.save(); g.translate(540, 622); g.scale(.85 + .15 * rp, .85 + .15 * rp); g.globalAlpha = Math.min(1, rp * 1.5);
      K.txt(g, 'rad(9) = ', -tot / 2, 46, 130, C.ink, { f: M, al: 'left' });
      K.txt(g, '3', -tot / 2 + w1, 46, 130, C.orange, { f: M, al: 'left' });
      g.restore();
    }

    // Bottom sky tag
    const tp = P(3.2, 3.75, 'outBack');
    if (tp > .01) {
      K.tag(g, 'each prime counts once', 540, 875 + Math.sin(t * 2.1 + 2.5) * 3.5, 840, 116, C.sky, 60, { sc: tp, rot: -.015, id: 55 });
    }
  };
})();
