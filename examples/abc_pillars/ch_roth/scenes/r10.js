// r10.js: Lean repo status — EffectiveRoth.lean, EffectiveSubspace.lean, Arithmetic.Roth.Subspace/SkolemProblem.lean (proofs posted 14 Dec, computer-checked).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.r10 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;

    K.tag(g, 'IN THE LEAN REPO', 540, 110, 620, 78, C.steel, 40, { bc: C.white });

    const files = [
      { name: 'EffectiveRoth.lean',            sub: 'rothExplicitThreshold  (explicit 2+ε cutoff)', col: C.orange, t0: 0.2 },
      { name: 'EffectiveSubspace.lean',        sub: 'Multi-dimensional effective subspace bound',    col: C.cobalt, t0: 0.7 },
      { name: 'Arithmetic.Roth.Subspace',      sub: '→  SkolemProblem.lean  (decidability)',        col: C.green,  t0: 1.2 },
    ];
    files.forEach((f, idx) => {
      const p = ob(cl((t - f.t0) / 0.35));
      if (p <= 0) return;
      const y = 265 + idx * 185;
      K.note(g, 540, y, 890, 150, C.panel, { bc: f.col, border: 10, sc: 0.94 + 0.06 * p });
      K.txt(g, f.name, 135, y - 10, 40, f.col === C.cobalt ? C.sky : f.col, { al: 'left', f: 'monospace' });
      K.txt(g, f.sub, 135, y + 44, 32, C.ink, { al: 'left' });
    });

    // Honest status banner
    const p4 = ob(cl((t - 1.9) / 0.4));
    if (p4 > 0) {
      K.note(g, 540, 865, 890, 175, C.coral, { border: 14, sc: 0.90 + 0.10 * p4 });
      K.txt(g, 'As of 24 Dec: proofs posted 14 Dec, computer-checked', 540, 850, 30, C.dark, { sc: 0.90 + 0.10 * p4 });
      K.txt(g, 'Statement match still open; no peer review found', 540, 905, 30, C.dark, { sc: 0.90 + 0.10 * p4 });
    }
  };
})();
