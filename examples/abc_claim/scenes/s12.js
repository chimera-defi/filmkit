// s12.js: Claim: here is a bound (33-36 s)
// Same number line (y=560); fog strips sweep off right; solid wall marked B (180 px flag) slams in;
// solution dots tick in left of the wall and stop; green check mark stamps on;
// label "search up to here" (80 px) with arrow to the wall.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';

  window.SCENES.s12 = function (g, t, K) {
    const lineY = 560;
    const wallX = 744;

    // Number line (same y=560 as s11 for clean match-cut)
    K.arrow(g, 64, lineY, 1018, lineY, 10, K.C.bone);
    for (let x = 110; x <= 960; x += 85) {
      K.line(g, x, lineY - 22, x, lineY + 22, 6, K.C.chalk, { a: 0.65 });
    }

    // Sweeping away the fog bank from s11 (0.0..0.65 s)
    const sweep = FK.prog(t, 0.0, 0.65, 'inOut3');
    if (sweep < 0.99) {
      const shiftX = sweep * 520;
      const stripXs = [620, 695, 770, 845, 920, 995];
      const stripAlphas = [0.10, 0.16, 0.22, 0.28, 0.34, 0.42];
      for (let i = 0; i < stripXs.length; i++) {
        g.save();
        g.fillStyle = K.C.chalk;
        g.globalAlpha = stripAlphas[i] * (1 - sweep);
        g.fillRect(stripXs[i] + shiftX, 332, 1080, 436);
        g.restore();
      }
    }

    // Solution dots strictly left of the wall — ticking in rapidly then stopping at the wall
    const dotXs = [132, 224, 324, 422, 514, 606, 686];
    for (let i = 0; i < dotXs.length; i++) {
      const t0 = 0.35 + i * 0.14;
      const sc = FK.prog(t, t0, t0 + 0.28, 'outBack');
      if (sc <= 0.01) continue;
      const r = 23 * sc;
      const bob = Math.sin(t * 2.8 + i * 0.7) * 3;
      K.dot(g, dotXs[i], lineY + bob, r + 5, K.C.bone, { sh: 0 });
      K.dot(g, dotXs[i], lineY + bob, r, K.C.green);
    }

    // Solid wall post + bold "B" flag (180 px) slamming down at wallX
    const pWall = FK.lerp(0.2, 1.0, FK.prog(t, 0.0, 0.62, 'outBack'));
    const wallDrop = (1 - pWall) * -320;
    const flagBob = Math.sin(t * 2.5) * 4;
    g.save();
    g.translate(0, wallDrop);

    // Post shadow + cream border + orange core
    K.line(g, wallX + 10, 154, wallX + 10, 730, 34, 'rgba(0,0,0,0.48)', { cap: 'butt' });
    K.line(g, wallX, 146, wallX, 722, 34, K.C.bone, { cap: 'butt' });
    K.line(g, wallX, 152, wallX, 716, 18, K.C.orange, { cap: 'butt' });
    // Base foot plate on the wall
    K.card(g, wallX, 728, 96, 26, K.C.bone, { border: 6, r: 8 });

    // Flag card attached to right of post: big "B" (180 px)
    K.card(g, wallX + 124, 266 + flagBob, 214, 214, K.C.orange, { border: 14, r: 22 });
    K.txt(g, 'B', wallX + 124, 330 + flagBob, 180, K.C.ink, { f: MONO, sh: false });
    g.restore();

    // Green check mark badge stamping on left of wall once dots stop
    const pChk = FK.prog(t, 1.55, 1.98, 'outBack');
    if (pChk > 0.01) {
      const chkBob = Math.sin(t * 2.6 + 1.0) * 5;
      const cx = 382, cy = 286 + chkBob;
      g.save();
      g.translate(cx, cy);
      g.scale(pChk, pChk);
      K.card(g, 0, 0, 186, 186, K.C.mustard, { border: 14, r: 93 });
      // Crisp white checkmark
      K.line(g, -46, 4, -12, 40, 22, K.C.white);
      K.line(g, -12, 40, 52, -36, 22, K.C.white);
      g.restore();
    }

    // Label "search up to here" (80 px) with arrow pointing to the wall
    const pLbl = FK.prog(t, 1.15, 1.68, 'outBack');
    if (pLbl > 0.01) {
      const lBob = Math.sin(t * 2.4 + 0.5) * 4;
      K.tag(g, 'search up to here', 392, 876 + lBob, 710, 114, K.C.bone, 76, {
        border: 12, r: 22, sc: pLbl, tc: K.C.ink,
      });
      // Arrow from right side of label up to the wall base
      const pArr = FK.prog(t, 1.38, 1.85, 'out3');
      if (pArr > 0.01) {
        const ax0 = 782, ay0 = 868 + lBob;
        const ax1 = FK.lerp(ax0, wallX + 12, pArr);
        const ay1 = FK.lerp(ay0, 766, pArr);
        K.arrow(g, ax0, ay0, ax1, ay1, 12, K.C.mustard);
      }
    }
  };
})();
