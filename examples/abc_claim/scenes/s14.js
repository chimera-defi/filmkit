// s14.js: Would give Fermat a second proof (39-42 s)
// Equation x^n + y^n = z^n (mono ~150 px, raised superscript n), crossed by a huge red X at 1.0 s + "no solutions",
// big "n large" (90 px), and two stacked ribbon tags: "Wiles 1995" (grey) and "second proof" (amber).
(() => {
  window.SCENES = window.SCENES || {};
  const MONO = 'DejaVu Sans Mono, monospace';
  const RED = '#d93829';

  function drawCrossX(g, K, cx, cy, hw, hh, t) {
    const p1 = FK.prog(t, 1.00, 1.34, 'out3');
    const p2 = FK.prog(t, 1.24, 1.58, 'out3');
    if (p1 <= 0.01) return;

    const stroke = (x0, y0, x1, y1, p) => {
      const ex = FK.lerp(x0, x1, p);
      const ey = FK.lerp(y0, y1, p);
      // Hard offset shadow
      K.line(g, x0 + 10, y0 + 14, ex + 10, ey + 14, 34, 'rgba(0,0,0,0.48)');
      // Cream outline
      K.line(g, x0, y0, ex, ey, 36, '#f7f4ec');
      // Bold red stroke
      K.line(g, x0, y0, ex, ey, 22, RED);
    };

    stroke(cx - hw, cy - hh, cx + hw, cy + hh, p1);
    if (p2 > 0.01) {
      stroke(cx + hw, cy - hh, cx - hw, cy + hh, p2);
    }
  }

  window.SCENES.s14 = function (g, t, K) {
    const bob1 = Math.sin(t * 2.4) * 5;
    const bob2 = Math.sin(t * 2.4 + 1.4) * 5;

    // Top badge: "n large" (90 px) — visible from t=0
    const nlSc = FK.lerp(0.90, 1.0, FK.prog(t, 0.0, 0.42, 'outBack'));
    K.tag(g, 'n large', 540, 145 + bob1, 460, 126, K.C.cobalt, 90, {
      f: MONO, rot: -0.022 + Math.sin(t * 1.8) * 0.008, sc: nlSc, border: 14, r: 24, tc: K.C.white,
    });

    // Main equation card: x^n + y^n = z^n — visible from t=0, with crisp pulse at 0.45 s
    const eqSc = FK.lerp(0.90, 1.0, FK.prog(t, 0.0, 0.48, 'outBack'));
    const eqY = 415 + bob2;
    g.save();
    g.translate(540, eqY);
    g.scale(eqSc, eqSc);

    K.card(g, 0, 0, 930, 260, K.C.ink, { border: 16, r: 28 });

    // Base variables & operators (mono 148 px), superscripts (mono 80 px, orange, raised)
    const baseY = 58;
    const supY = -20;
    const terms = [
      { v: 'x', x: -345 },
      { v: 'y', x: -65 },
      { v: 'z', x: 225 },
    ];
    for (const tm of terms) {
      K.txt(g, tm.v, tm.x, baseY, 150, K.C.white, { f: MONO, sh: false });
      K.txt(g, 'n', tm.x + 76, supY, 82, K.C.orange, { f: MONO, sh: false });
    }
    K.txt(g, '+', -185, baseY - 6, 136, K.C.chalk, { f: MONO, sh: false });
    K.txt(g, '=', 95, baseY - 6, 136, K.C.chalk, { f: MONO, sh: false });

    g.restore();

    // Huge red X draws across equation at t=1.0 s
    drawCrossX(g, K, 540, eqY, 430, 145, t);

    // "no solutions" stamp pops on lower edge of X at t=1.45 s
    const nsP = FK.prog(t, 1.42, 1.82, 'outBack');
    if (nsP > 0.01) {
      K.tag(g, 'no solutions', 540, eqY + 150, 480, 92, K.C.oxblood, 58, {
        rot: -0.032 + Math.sin(t * 2.1) * 0.008, sc: nsP, border: 12, r: 20, tc: K.C.white,
      });
    }

    // Two stacked ribbon tags sliding in: "Wiles 1995" (grey) and "second proof" (amber)
    const pW = FK.prog(t, 1.35, 1.92, 'outBack');
    if (pW > 0.01) {
      const wx = FK.lerp(-360, 505, pW) + Math.sin(t * 2.0) * 4;
      K.tag(g, 'Wiles 1995', wx, 748 + bob1 * 0.7, 560, 108, K.C.chalk, 68, {
        rot: -0.018, border: 12, r: 22, tc: K.C.ink,
      });
    }

    const pS = FK.prog(t, 1.72, 2.28, 'outBack');
    if (pS > 0.01) {
      const sx = FK.lerp(1440, 575, pS) - Math.sin(t * 2.0 + 1) * 4;
      K.tag(g, 'second proof', sx, 895 + bob2 * 0.7, 620, 108, K.C.orange, 68, {
        rot: 0.018, border: 12, r: 22, tc: K.C.ink,
      });
    }
  };
})();
