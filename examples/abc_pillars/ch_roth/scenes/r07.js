// r07.js: Multi-dimensional leap — Schmidt's Subspace Theorem (EffectiveSubspace.lean).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r07 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, e3 = FK.ease.out3, ob = FK.ease.outBack;

    K.tag(g, 'EffectiveSubspace.lean', 540, 118, 660, 82, C.steel, 40, { bc: C.cobalt, tc: C.sky, f: 'monospace' });

    // 3D subspace diagram card
    K.note(g, 540, 470, 920, 520, C.panel, { bc: C.white, border: 10 });
    const cx = 540, cy = 475;

    // 3D coordinate axes
    K.arrow(g, cx, cy, cx + 310, cy + 50, 5, C.grey, 1);
    K.arrow(g, cx, cy, cx - 230, cy + 145, 5, C.grey, 1);
    K.arrow(g, cx, cy, cx, cy - 210, 5, C.grey, 1);

    // Two translucent intersecting planes (proper subspaces)
    const p1 = e3(cl((t - 0.35) / 0.8));
    if (p1 > 0) {
      g.save();
      g.globalAlpha = 0.28 * p1;
      g.fillStyle = C.cobalt;
      g.beginPath();
      g.moveTo(cx - 260, cy - 110); g.lineTo(cx + 220, cy - 170);
      g.lineTo(cx + 260, cy + 120); g.lineTo(cx - 220, cy + 180);
      g.closePath(); g.fill();
      g.restore();
      K.stroke(g, [[cx - 260, cy - 110], [cx + 220, cy - 170], [cx + 260, cy + 120], [cx - 220, cy + 180], [cx - 260, cy - 110]], 5, C.sky, p1);
    }
    const p2 = e3(cl((t - 0.9) / 0.8));
    if (p2 > 0) {
      g.save();
      g.globalAlpha = 0.25 * p2;
      g.fillStyle = C.orange;
      g.beginPath();
      g.moveTo(cx - 180, cy - 185); g.lineTo(cx + 290, cy - 45);
      g.lineTo(cx + 180, cy + 185); g.lineTo(cx - 290, cy + 45);
      g.closePath(); g.fill();
      g.restore();
      K.stroke(g, [[cx - 180, cy - 185], [cx + 290, cy - 45], [cx + 180, cy + 185], [cx - 290, cy + 45], [cx - 180, cy - 185]], 5, C.orange, p2);
    }

    // Lattice points trapped inside the planes
    const pts = [
      [-150, -35], [-75, 10], [85, -75], [160, 25], [-110, 80], [45, 75], [120, -20]
    ];
    pts.forEach(([dx, dy], idx) => {
      const dp = ob(cl((t - 1.5 - idx * 0.14) / 0.28));
      if (dp <= 0) return;
      K.blob(g, cx + dx, cy + dy, 11 * dp, idx % 2 ? C.mustard : C.green);
    });

    // Bottom formula card
    const bP = ob(cl((t - 2.3) / 0.4));
    if (bP > 0) {
      K.note(g, 540, 855, 900, 195, C.cobalt, { border: 12, sc: 0.92 + 0.08 * bP });
      K.txt(g, '|L₁(x) · L₂(x) · … · Lₙ(x)|  <  ‖x‖⁻ᵉ', 540, 845, 44, C.white, { a: bP });
      K.txt(g, 'Every solution lies in finitely many flat subspaces', 540, 912, 32, C.sky, { a: bP });
    }
  };
})();
