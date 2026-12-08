// s20.js: Encryption? No link found. (57-60 s)
// Big amber padlock with ink shackle in the centre that stays closed with a gentle jiggle;
// red dagger-like arrow labelled "abc" flies in from the left and bounces off with a spark + "TINK!";
// two keys with "RSA" and "elliptic curves" (74 px); green check stamp.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';
  const AMBER = '#f2a33a';
  const RED = '#d93829';

  function drawPadlock(g, K, cx, cy, rot) {
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);

    // Shackle path helper (closed U-arch above body)
    const shacklePath = (ox, oy) => {
      g.beginPath();
      g.moveTo(-92 + ox, -95 + oy);
      g.lineTo(-92 + ox, -195 + oy);
      g.arc(ox, -195 + oy, 92, Math.PI, 0, false);
      g.lineTo(92 + ox, -95 + oy);
    };

    // Shackle shadow
    g.save();
    g.lineCap = 'round';
    g.strokeStyle = 'rgba(0,0,0,0.48)';
    g.lineWidth = 68;
    shacklePath(12, 16);
    g.stroke();
    // Shackle cream die-cut border
    g.strokeStyle = '#f7f4ec';
    g.lineWidth = 68;
    shacklePath(0, 0);
    g.stroke();
    // Shackle ink fill
    g.strokeStyle = K.C.ink;
    g.lineWidth = 44;
    shacklePath(0, 0);
    g.stroke();
    // Subtle metallic chalk inner highlight so shackle reads crisply
    g.strokeStyle = 'rgba(217,221,226,0.35)';
    g.lineWidth = 8;
    shacklePath(-8, -4);
    g.stroke();
    g.restore();

    // Padlock body (amber die-cut card)
    K.card(g, 0, 28, 316, 268, AMBER, { border: 16, r: 30 });

    // Keyhole in centre of body
    K.dot(g, 0, 8, 34, K.C.ink, { sh: 0 });
    g.fillStyle = K.C.ink;
    g.beginPath();
    g.moveTo(-16, 18);
    g.lineTo(16, 18);
    g.lineTo(28, 102);
    g.lineTo(-28, 102);
    g.closePath();
    g.fill();

    g.restore();
  }

  function drawDaggerArrow(g, K, x, y, rot) {
    g.save();
    g.translate(x, y);
    g.rotate(rot);

    // Dagger arrow polygon (pointing right, tip at x=+165)
    const drawPoly = (ox, oy, pad, col) => {
      g.fillStyle = col;
      g.beginPath();
      g.moveTo(-155 - pad + ox, -52 - pad + oy);
      g.lineTo(68 + ox, -52 - pad + oy);
      g.lineTo(68 + ox, -84 - pad + oy);
      g.lineTo(175 + pad * 1.4 + ox, oy);
      g.lineTo(68 + ox, 84 + pad + oy);
      g.lineTo(68 + ox, 52 + pad + oy);
      g.lineTo(-155 - pad + ox, 52 + pad + oy);
      g.lineTo(-125 - pad + ox, oy);
      g.closePath();
      g.fill();
    };

    drawPoly(10, 14, 12, 'rgba(0,0,0,0.48)');
    drawPoly(0, 0, 12, '#f7f4ec');
    drawPoly(0, 0, 0, RED);

    K.txt(g, 'abc', -26, 22, 66, K.C.white, { f: MONO, sh: false });
    g.restore();
  }

  function drawKeyBadge(g, K, cx, cy, label, w, col, sc, rot) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);
    g.scale(sc, sc);

    // Key shaft & teeth extending to the left of the tag
    const kx = -w / 2 - 42;
    K.line(g, kx - 80 + 8, 10, kx + 20 + 8, 10, 22, 'rgba(0,0,0,0.45)');
    K.line(g, kx - 80, 0, kx + 20, 0, 22, K.C.brass);
    K.line(g, kx - 62, 4, kx - 62, 40, 18, K.C.brass);
    K.line(g, kx - 30, 4, kx - 30, 32, 18, K.C.brass);
    K.ring(g, kx + 18, 0, 26, 14, K.C.brass, 1);

    // Label tag mounted on the key bow
    K.tag(g, label, 18, 0, w, 106, col, 74, { border: 12, r: 22 });
    g.restore();
  }

  window.SCENES.s20 = function (g, t, K) {
    const lockX = 635;
    const lockY = 440;
    const hitT = 0.82;

    // 1. Padlock jiggle on impact + gentle continuous idle jiggle
    let lockRot = Math.sin(t * 2.5) * 0.025;
    let lockDx = 0;
    if (t >= hitT && t < hitT + 0.65) {
      const u = (t - hitT) / 0.65;
      const damp = Math.exp(-u * 4.5);
      lockRot += Math.sin(u * Math.PI * 5) * 0.14 * damp;
      lockDx = Math.sin(u * Math.PI * 3) * 18 * damp;
    }
    drawPadlock(g, K, lockX + lockDx, lockY + Math.sin(t * 2.1) * 5, lockRot);

    // 2. Red dagger arrow "abc" flies in from left and bounces off the lock
    let ax, ay, arot;
    if (t < hitT) {
      const p = FK.prog(t, 0.05, hitT, 'inOut3');
      ax = FK.lerp(185, lockX - 315, p);
      ay = FK.lerp(465, lockY + 25, p);
      arot = FK.lerp(-0.08, 0.02, p);
    } else {
      const b = FK.prog(t, hitT, hitT + 1.05, 'out3');
      const drift = Math.sin((t - hitT) * 2.4) * 6;
      ax = FK.lerp(lockX - 315, 195, b);
      ay = FK.lerp(lockY + 25, 565, b) - Math.sin(b * Math.PI) * 85 + drift;
      arot = FK.lerp(0.02, -0.52, b) + Math.sin(t * 2.0) * 0.03;
    }
    drawDaggerArrow(g, K, ax, ay, arot);

    // 3. Impact spark + "TINK!" shape at hit point
    const spX = lockX - 178;
    const spY = lockY + 22;
    if (t >= hitT && t < hitT + 0.85) {
      const su = (t - hitT) / 0.85;
      const fade = 1 - FK.prog(t, hitT + 0.45, hitT + 0.85, 'linear');
      for (let i = 0; i < 7; i++) {
        const ang = -2.35 + i * 0.48;
        const r0 = 18 + 40 * su;
        const r1 = 56 + 68 * su;
        K.line(
          g,
          spX + Math.cos(ang) * r0,
          spY + Math.sin(ang) * r0,
          spX + Math.cos(ang) * r1,
          spY + Math.sin(ang) * r1,
          10 * (1 - su * 0.5),
          i % 2 ? K.C.white : K.C.mustard,
          { a: fade }
        );
      }
    }

    const tinkP = FK.prog(t, hitT, hitT + 0.35, 'outBack');
    const tinkFade = 1 - FK.prog(t, hitT + 1.15, hitT + 1.65, 'linear');
    if (tinkP > 0.01 && tinkFade > 0.01) {
      g.save();
      g.globalAlpha = tinkFade;
      K.tag(g, 'tink!', spX - 55, spY - 125 - (t - hitT) * 18, 196, 86, K.C.mustard, 58, {
        border: 10, r: 18, rot: -0.18, sc: tinkP, tc: K.C.ink,
      });
      g.restore();
    }

    // 4. Green check stamp slamming onto top-right of the padlock
    const chkP = FK.prog(t, 1.35, 1.78, 'outBack');
    if (chkP > 0.01) {
      const chX = lockX + 165;
      const chY = lockY - 110 + Math.sin(t * 2.4) * 4;
      g.save();
      g.translate(chX, chY);
      g.rotate(0.10 + Math.sin(t * 2.0) * 0.02);
      g.scale(chkP, chkP);
      K.dot(g, 0, 0, 72, '#f7f4ec');
      K.dot(g, 0, 0, 62, K.C.green, { sh: 0 });
      K.line(g, -26, 4, -6, 24, 15, K.C.white);
      K.line(g, -6, 24, 30, -22, 15, K.C.white);
      g.restore();
    }

    // 5. Two small keys at the bottom with "RSA" and "elliptic curves" (74 px)
    const pRsa = FK.prog(t, 1.15, 1.62, 'outBack');
    drawKeyBadge(g, K, 265, 775 + Math.sin(t * 2.4) * 5, 'RSA', 230, K.C.cobalt, pRsa, -0.025);

    const pEcc = FK.prog(t, 1.55, 2.02, 'outBack');
    drawKeyBadge(g, K, 635, 902 + Math.sin(t * 2.4 + 1.4) * 5, 'elliptic curves', 610, K.C.forest, pEcc, 0.018);
  };
})();
