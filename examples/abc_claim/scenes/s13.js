// s13.js: It would find every point / Effective Mordell (36-39 s)
// Crisp die-cut genus-2 double-hole surface in teal, amber rational points popping in on its skin,
// "genus 2" stamp (90 px), "Faltings 1983 / Fields Medal 1986" tag (56 px), and a magnifier ring sweeping across.
(() => {
  window.SCENES = window.SCENES || {};
  const TEAL = '#1c6e6b';
  const CREAM = '#f7f4ec';

  // Draw a crisp horizontal double-torus (peanut / figure-eight silhouette) with two holes
  function doubleTorusPath(g, rx, ry, pinch) {
    g.beginPath();
    g.moveTo(0, -ry * pinch);
    g.bezierCurveTo(rx * 0.32, -ry * 1.08, rx, -ry * 1.02, rx, 0);
    g.bezierCurveTo(rx, ry * 1.02, rx * 0.32, ry * 1.08, 0, ry * pinch);
    g.bezierCurveTo(-rx * 0.32, ry * 1.08, -rx, ry * 1.02, -rx, 0);
    g.bezierCurveTo(-rx, -ry * 1.02, -rx * 0.32, -ry * 1.08, 0, -ry * pinch);
    g.closePath();
  }

  function drawSurface(g, K, cx, cy, sc, bob) {
    g.save();
    g.translate(cx, cy + bob);
    g.scale(sc, sc);

    const rx = 430, ry = 205, pinch = 0.72;
    const holeX = 200, holeRx = 86, holeRy = 54;

    // Hard offset shadow of outer body
    g.save();
    g.translate(14, 18);
    doubleTorusPath(g, rx + 16, ry + 16, pinch);
    g.fillStyle = 'rgba(0,0,0,0.5)';
    g.fill();
    g.restore();

    // Cream die-cut outer border
    doubleTorusPath(g, rx + 16, ry + 16, pinch);
    g.fillStyle = CREAM;
    g.fill();

    // Flat teal surface fill + subtle top-to-bottom card sheen
    doubleTorusPath(g, rx, ry, pinch);
    g.fillStyle = TEAL;
    g.fill();
    g.save();
    doubleTorusPath(g, rx, ry, pinch);
    g.clip();
    const sheen = g.createLinearGradient(0, -ry, 0, ry);
    sheen.addColorStop(0, 'rgba(255,255,255,0.22)');
    sheen.addColorStop(0.5, 'rgba(255,255,255,0)');
    sheen.addColorStop(1, 'rgba(0,0,0,0.18)');
    g.fillStyle = sheen;
    g.fillRect(-rx, -ry, rx * 2, ry * 2);
    g.restore();

    // Subtle crisp contour ridge lines on the surface (graphic-design detail)
    g.save();
    doubleTorusPath(g, rx - 22, ry - 22, pinch);
    g.strokeStyle = 'rgba(247,244,236,0.18)';
    g.lineWidth = 4;
    g.stroke();
    g.restore();

    // Two crisp holes with cream rim and steel interior
    for (const sx of [-holeX, holeX]) {
      // Cream border rim around hole
      g.beginPath();
      g.ellipse(sx, 0, holeRx + 12, holeRy + 12, 0, 0, K.TAU);
      g.fillStyle = CREAM;
      g.fill();
      // Steel cut-out hole
      g.beginPath();
      g.ellipse(sx, 0, holeRx, holeRy, 0, 0, K.TAU);
      g.fillStyle = K.C.steel;
      g.fill();
      // Crisp inner shadow crescent on top-left of hole
      g.save();
      g.beginPath();
      g.ellipse(sx, 0, holeRx, holeRy, 0, 0, K.TAU);
      g.clip();
      g.beginPath();
      g.ellipse(sx + 10, 12, holeRx, holeRy, 0, 0, K.TAU);
      g.strokeStyle = 'rgba(0,0,0,0.45)';
      g.lineWidth = 14;
      g.stroke();
      g.restore();
    }

    g.restore();
  }

  function drawMagnifier(g, K, x, y, sc, a) {
    if (a <= 0.01 || sc <= 0.01) return;
    g.save();
    g.translate(x, y);
    g.scale(sc, sc);
    g.globalAlpha *= a;

    const r = 82;
    const ang = 0.85; // handle down-right
    const hx0 = Math.cos(ang) * (r + 6), hy0 = Math.sin(ang) * (r + 6);
    const hx1 = Math.cos(ang) * (r + 110), hy1 = Math.sin(ang) * (r + 110);

    // Hard shadow
    g.save();
    g.translate(10, 14);
    K.line(g, hx0, hy0, hx1, hy1, 26, 'rgba(0,0,0,0.48)');
    K.ring(g, 0, 0, r, 22, 'rgba(0,0,0,0.48)', 1);
    g.restore();

    // Crisp glass tint inside ring
    g.beginPath();
    g.arc(0, 0, r - 10, 0, K.TAU);
    g.fillStyle = 'rgba(244,241,234,0.14)';
    g.fill();

    // Crosshair ticks inside magnifier
    K.line(g, -r + 22, 0, -r + 36, 0, 5, CREAM, { a: 0.7 });
    K.line(g, r - 36, 0, r - 22, 0, 5, CREAM, { a: 0.7 });
    K.line(g, 0, -r + 22, 0, -r + 36, 5, CREAM, { a: 0.7 });
    K.line(g, 0, r - 36, 0, r - 22, 5, CREAM, { a: 0.7 });

    // Handle + ring
    K.line(g, hx0, hy0, hx1, hy1, 26, K.C.brass);
    K.line(g, hx0, hy0, hx1, hy1, 10, CREAM);
    K.ring(g, 0, 0, r, 20, CREAM, 1);
    K.ring(g, 0, 0, r, 10, K.C.brass, 1);

    g.restore();
  }

  window.SCENES.s13 = function (g, t, K) {
    const cx = 540, cy = 485;
    const surfBob = Math.sin(t * 2.2) * 6;
    const surfSc = FK.lerp(0.90, 1.0, FK.prog(t, 0.0, 0.45, 'outBack'));

    // Top stamp: "genus 2" (90 px) — visible from t=0
    const gSc = FK.lerp(0.92, 1.0, FK.prog(t, 0.0, 0.40, 'outBack'));
    const gBob = Math.sin(t * 2.5 + 0.6) * 4;
    K.tag(g, 'genus 2', 540, 145 + gBob, 470, 126, K.C.mustard, 90, {
      rot: -0.025 + Math.sin(t * 1.8) * 0.008, sc: gSc, border: 14, r: 24, tc: K.C.ink,
    });

    // Double-hole teal surface — visible from t=0
    drawSurface(g, K, cx, cy, surfSc, surfBob);

    // Rational points (crisp amber dots with cream border) appearing one by one on the skin
    const pts = [
      { dx: -345, dy: -65, t0: 0.20 },
      { dx: -255, dy: 122, t0: 0.42 },
      { dx: -118, dy: -115, t0: 0.64 },
      { dx: 0,    dy: 68,  t0: 0.86 },
      { dx: 112,  dy: -118, t0: 1.08 },
      { dx: 245,  dy: 124, t0: 1.30 },
      { dx: 350,  dy: -55, t0: 1.52 },
      { dx: -355, dy: 58,  t0: 1.72 },
    ];

    for (let i = 0; i < pts.length; i++) {
      const pt = pts[i];
      const p = FK.prog(t, pt.t0, pt.t0 + 0.34, 'outBack');
      if (p <= 0.01) continue;
      const px = cx + pt.dx * surfSc;
      const py = cy + surfBob + pt.dy * surfSc;

      // Crisp expanding ping ring on entry
      const ringP = FK.prog(t, pt.t0, pt.t0 + 0.55, 'out3');
      if (ringP > 0.01 && ringP < 0.99) {
        K.ring(g, px, py, 16 + ringP * 38, 6 * (1 - ringP), K.C.mustard, 1 - ringP);
      }

      // Die-cut amber dot (cream rim + orange/mustard core)
      const r = 16 * p;
      K.dot(g, px, py, r + 5, CREAM);
      K.dot(g, px, py, r, i % 2 === 0 ? K.C.orange : K.C.mustard, { sh: 0 });
    }

    // Magnifier ring sweeps once along the surface (left to right), then settles on right point
    const magIn = FK.prog(t, 0.35, 0.70, 'outBack');
    const sweep = FK.prog(t, 0.55, 2.25, 'inOut3');
    const magX = FK.lerp(cx - 345, cx + 350, sweep) + Math.sin(t * 2.4) * 5;
    const magY = cy + surfBob + Math.sin(sweep * Math.PI * 2) * 85 - 20 + Math.cos(t * 2.1) * 4;
    drawMagnifier(g, K, magX, magY, magIn, magIn);

    // Bottom tag: "Faltings 1983" / "Fields Medal 1986" (56 px, two lines)
    const tagP = FK.prog(t, 1.35, 1.88, 'outBack');
    if (tagP > 0.01) {
      const tBob = Math.sin(t * 2.4 + 1.8) * 5;
      const ty = 865 + tBob;
      g.save();
      g.translate(540, ty);
      g.rotate(0.016 + Math.sin(t * 1.7) * 0.006);
      g.scale(tagP, tagP);
      K.card(g, 0, 0, 740, 168, K.C.bone, { border: 14, r: 24 });
      K.txt(g, 'Faltings 1983', 0, -14, 56, K.C.ink, { sh: false });
      K.txt(g, 'Fields Medal 1986', 0, 54, 56, K.C.oxblood, { sh: false });
      g.restore();
    }
  };
})();
