// t10: Not solved. A master key? (3 s). Big pen-drawn key in centre with offset mustard fill; 'SOLVED' crossed out on left; equations note on right.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t10 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.0) * 5;

    // Left white note: 'SOLVED' with coral pen cross-out
    const popL = P(0, .35, 'outBack'), xp = P(.25, .8, 'inOut3');
    g.save(); g.translate(275, 175 + bob * .7); g.rotate(-.042); g.scale(.9 + .1 * popL, .9 + .1 * popL);
    K.note(g, 0, 0, 380, 140, C.white, { lw: 8, id: 1001 });
    K.txt(g, 'SOLVED', 0, 26, 76, C.ink);
    K.line(g, -155, -52, 155, 52, 15, C.coral, Math.min(1, xp * 2), 1005, { amp: 2.5 });
    K.line(g, 155, -52, -155, 52, 15, C.coral, Math.max(0, xp * 2 - 1), 1006, { amp: 2.5 });
    g.restore();

    // Centre big pen-drawn key (~530 px wide): ring bow + shaft + 3 teeth, offset mustard fill
    const bowP = P(.05, .85, 'inOut3'), holeP = P(.5, 1.05, 'inOut3'), shaftP = P(.72, 1.3, 'inOut3');
    const t1P = P(1.12, 1.4, 'out3'), t2P = P(1.26, 1.54, 'out3'), t3P = P(1.4, 1.68, 'out3');
    const fillA = P(.15, .9, 'out3');
    const kx = 540, ky = 475 + bob;
    g.save(); g.translate(kx, ky); g.rotate(-.055 + Math.sin(t * 1.9) * .015);
    // Offset mustard flat fill (bow ring + shaft + 3 teeth)
    const ox = 13, oy = 11;
    g.save(); g.globalAlpha = Math.max(.2, fillA); g.fillStyle = C.mustard;
    g.beginPath(); g.arc(-160 + ox, oy, 108, 0, K.TAU); g.arc(-160 + ox, oy, 46, 0, K.TAU, true); g.fill('evenodd');
    g.beginPath(); g.roundRect(-62 + ox, -14 + oy, 326, 28, 10); g.fill();
    [[118, 78], [178, 54], [238, 88]].forEach(([tx, th]) => {
      g.beginPath(); g.roundRect(tx - 12 + ox, 4 + oy, 24, th, 6); g.fill();
    });
    g.restore();

    // Pen-drawn ink outlines: ring bow (K.circ), shaft (K.line), 3 teeth (K.line)
    K.circ(g, -160, 0, 108, 13, C.ink, Math.max(.22, bowP), 1010, { amp: 3.5 });
    K.circ(g, -160, 0, 46, 10, C.ink, holeP, 1011, { amp: 2.2 });
    K.line(g, -54, -12, 260, -12, 10, C.ink, shaftP, 1012, { amp: 2.5 });
    K.line(g, -54, 12, 260, 12, 10, C.ink, shaftP, 1013, { amp: 2.5 });
    K.line(g, 260, -12, 260, 12, 10, C.ink, P(1.2, 1.35, 'out3'), 1014, { amp: 1 });
    // Three teeth
    K.stroke(g, [[108, 12], [108, 82], [128, 82], [128, 12]], 10, C.ink, t1P, 1020, { amp: 2 });
    K.stroke(g, [[168, 12], [168, 58], [188, 58], [188, 12]], 10, C.ink, t2P, 1021, { amp: 2 });
    K.stroke(g, [[228, 12], [228, 92], [248, 92], [248, 12]], 10, C.ink, t3P, 1022, { amp: 2 });
    g.restore();

    // Right note: 'equations: whole-number and fraction solutions' (56 px, 3 lines)
    const popR = P(1.35, 1.9, 'outBack');
    if (popR > .01) {
      g.save(); g.translate(650, 830 - bob * .6); g.rotate(.02); g.scale(.86 + .14 * popR, .86 + .14 * popR); g.globalAlpha = Math.min(1, popR * 2);
      K.note(g, 0, 0, 670, 256, C.sky, { lw: 8, id: 1030 });
      K.txt(g, 'equations:', 0, -40, 56, C.ink);
      K.line(g, -155, -26, 155, -28, 7, C.ink, P(2.05, 2.65, 'out3'), 1031, { amp: 2 });
      K.txt(g, 'whole-number and', 0, 28, 56, C.ink);
      K.txt(g, 'fraction solutions', 0, 94, 56, C.ink);
      g.restore();
    }
  };
})();
