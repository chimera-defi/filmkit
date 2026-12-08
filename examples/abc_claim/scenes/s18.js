// s18.js: Claimed: decidable for any order (51-54 s)
// Big green check-stamp ring (200 px) slamming onto a tile stack; "decidable" (130 px) and "any order" (90 px);
// ruler scale labelled "look this far" (70 px) with arrow pointing to a hugely long ruler running off the right edge;
// "loop termination" (64 px) tag next to a looping circular arrow that stops at an octagon stop sign.
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';
  const CREAM = '#f7f4ec';

  function drawCheckStamp(g, K, cx, cy, sc, a) {
    if (sc <= 0.01 || a <= 0.01) return;
    g.save();
    g.translate(cx, cy);
    g.scale(sc, sc);
    g.globalAlpha *= a;

    const r = 100; // 200 px diameter check-stamp ring

    // Hard offset shadow
    K.ring(g, 10, 14, r, 24, 'rgba(0,0,0,0.5)', 1);

    // Cream outer halo ring + green stamp ring + inner thin ring
    K.ring(g, 0, 0, r, 26, CREAM, 1);
    K.ring(g, 0, 0, r, 16, K.C.mustard, 1);
    K.ring(g, 0, 0, r - 20, 4, K.C.mustard, 0.9);

    // Semi-opaque dark disc backing so checkmark pops cleanly over tiles
    g.beginPath();
    g.arc(0, 0, r - 12, 0, K.TAU);
    g.fillStyle = 'rgba(14,15,18,0.72)';
    g.fill();

    // Bold green checkmark
    g.strokeStyle = K.C.mustard;
    g.lineWidth = 22;
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.beginPath();
    g.moveTo(-42, 4);
    g.lineTo(-10, 38);
    g.lineTo(48, -32);
    g.stroke();

    g.restore();
  }

  function drawOctagonStop(g, K, cx, cy, r, sc) {
    if (sc <= 0.01) return;
    g.save();
    g.translate(cx, cy);
    g.scale(sc, sc);

    const octPath = (rad) => {
      g.beginPath();
      for (let i = 0; i < 8; i++) {
        const ang = (i + 0.5) * (Math.PI / 4);
        const px = Math.cos(ang) * rad;
        const py = Math.sin(ang) * rad;
        if (i === 0) g.moveTo(px, py); else g.lineTo(px, py);
      }
      g.closePath();
    };

    // Hard shadow
    g.save();
    g.translate(8, 10);
    octPath(r + 8);
    g.fillStyle = 'rgba(0,0,0,0.48)';
    g.fill();
    g.restore();

    // Cream border + red octagon + thin white inner octagon
    octPath(r + 8);
    g.fillStyle = CREAM;
    g.fill();

    octPath(r);
    g.fillStyle = K.C.oxblood;
    g.fill();

    octPath(r - 9);
    g.strokeStyle = K.C.white;
    g.lineWidth = 4;
    g.stroke();

    // Crisp horizontal stop bar inside (clean universal icon, readable at any size)
    K.line(g, -r * 0.42, 0, r * 0.42, 0, 12, K.C.white);

    g.restore();
  }

  function drawLoopStop(g, K, cx, cy, t) {
    const p = FK.prog(t, 1.55, 2.25, 'out3');
    if (p <= 0.01) return;
    const R = 64;
    // Circular looping arrow sweeping clockwise from bottom-left around top and stopping right at the stop sign on the right
    const a0 = Math.PI * 0.72;
    const a1 = Math.PI * 1.82;
    const aCur = FK.lerp(a0, a1, p);

    g.save();
    g.translate(cx, cy);
    // Shadow
    g.strokeStyle = 'rgba(0,0,0,0.45)';
    g.lineWidth = 14;
    g.lineCap = 'round';
    g.beginPath();
    g.arc(6, 8, R, a0, aCur);
    g.stroke();

    // Crisp white/orange loop arc
    g.strokeStyle = K.C.mustard;
    g.lineWidth = 14;
    g.beginPath();
    g.arc(0, 0, R, a0, aCur);
    g.stroke();

    // Arrowhead at tip of arc
    if (p > 0.35) {
      const tipX = Math.cos(aCur) * R;
      const tipY = Math.sin(aCur) * R;
      const tan = aCur + Math.PI / 2;
      const L = 24;
      g.fillStyle = K.C.mustard;
      g.beginPath();
      g.moveTo(tipX + Math.cos(tan) * L * 0.5, tipY + Math.sin(tan) * L * 0.5);
      g.lineTo(tipX + Math.cos(tan + 2.4) * L, tipY + Math.sin(tan + 2.4) * L);
      g.lineTo(tipX + Math.cos(tan - 2.4) * L, tipY + Math.sin(tan - 2.4) * L);
      g.closePath();
      g.fill();
    }
    g.restore();

    // Stop sign octagon sitting right where the loop terminates
    const stopP = FK.prog(t, 1.92, 2.32, 'outBack');
    drawOctagonStop(g, K, cx + 68, cy + 28, 44, stopP);
  }

  window.SCENES.s18 = function (g, t, K) {
    const bob = Math.sin(t * 2.3) * 5;

    // Top-left: tile stack (3 staggered die-cut tiles) — visible from t=0
    const stSc = FK.lerp(0.92, 1.0, FK.prog(t, 0.0, 0.35, 'outBack'));
    const stackX = 195, stackY = 212 + bob;
    const stackCols = [K.C.cobalt, K.C.brass, K.C.bone];
    for (let i = 0; i < 3; i++) {
      K.card(g, stackX + (i - 1) * 18, stackY + (1 - i) * 18, 170, 170, stackCols[i], {
        rot: (i - 1) * 0.06, sc: stSc, border: 12, r: 22,
      });
    }

    // Big green check-stamp ring (200 px) slamming onto the tile stack
    const slamT = FK.prog(t, 0.22, 0.60, 'out3');
    if (slamT > 0.01) {
      const slamSc = FK.lerp(1.65, 1.0, slamT) + Math.sin(FK.prog(t, 0.55, 0.90, 'linear') * Math.PI) * 0.04;
      const slamA = FK.clamp((t - 0.22) / 0.12, 0, 1);
      drawCheckStamp(g, K, stackX, stackY, slamSc, slamA);
    }

    // Top-right: "decidable" (130 px) and "any order" (90 px)
    const decP = FK.lerp(0.92, 1.0, FK.prog(t, 0.0, 0.45, 'outBack'));
    K.txt(g, 'decidable', 692, 206 + bob * 0.6, 126, K.C.white, { sc: decP });
    const ordP = FK.prog(t, 0.45, 0.92, 'outBack');
    if (ordP > 0.01) {
      K.txt(g, 'any order', 692, 314 + bob * 0.6, 90, K.C.mustard, { sc: ordP });
    }

    // Middle: "look this far" (70 px) + arrow + hugely long ruler shooting off the right edge
    const rP = FK.prog(t, 0.78, 1.55, 'out3');
    if (rP > 0.01) {
      const ry = 568;
      // Label "look this far" (70 px) + arrow pointing right
      const lP = FK.prog(t, 0.78, 1.18, 'outBack');
      K.txt(g, 'look this far', 288, ry - 86, 70, K.C.white, { sc: lP });
      const arrEnd = FK.lerp(560, 1025, FK.prog(t, 0.95, 1.55, 'out3'));
      K.arrow(g, 555, ry - 108, arrEnd, ry - 108, 12, K.C.orange);

      // Ruler bar extending from x=60 past the right edge (x=1140)
      const rx0 = 56;
      const rw = FK.lerp(180, 1090, rP);
      const rh = 86;
      const b = 10;

      // Hard shadow
      g.fillStyle = 'rgba(0,0,0,0.48)';
      g.fillRect(rx0 - b + 10, ry - rh / 2 - b + 14, rw + b, rh + 2 * b);
      // Cream border
      g.fillStyle = CREAM;
      g.fillRect(rx0 - b, ry - rh / 2 - b, rw + b, rh + 2 * b);
      // Flat brass/mustard ruler body
      g.fillStyle = K.C.brass;
      g.fillRect(rx0, ry - rh / 2, rw, rh);

      // Crisp dark ruler ticks (slow continuous drift right after 1.5s to emphasize endless length)
      const drift = Math.max(0, t - 1.45) * 48;
      g.save();
      g.beginPath();
      g.rect(rx0, ry - rh / 2, rw, rh);
      g.clip();
      for (let i = -2; i < 42; i++) {
        const tx = rx0 + 24 + i * 32 - (drift % 160);
        if (tx < rx0 || tx > rx0 + rw) continue;
        const major = ((i % 5) + 5) % 5 === 0;
        const th = major ? 42 : 22;
        K.line(g, tx, ry - rh / 2 + 4, tx, ry - rh / 2 + 4 + th, major ? 6 : 4, K.C.ink);
      }
      g.restore();
    }

    // Bottom: "loop termination" (64 px) tag + looping circular arrow stopping at a stop sign
    const ltP = FK.prog(t, 1.42, 1.92, 'outBack');
    if (ltP > 0.01) {
      K.tag(g, 'loop termination', 368, 845 - bob * 0.6, 610, 114, K.C.cobalt, 64, {
        rot: -0.014, sc: ltP, border: 14, r: 22, tc: K.C.white,
      });
    }
    drawLoopStop(g, K, 842, 845 - bob * 0.6, t);
  };
})();
