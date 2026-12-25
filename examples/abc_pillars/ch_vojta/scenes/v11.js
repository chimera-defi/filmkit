// v11.js: Master Key — proofs posted 14 Dec, computer-checked; match open.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v11 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 46);

    // Big stylized golden Master Key drawn crisply in center-top
    const bob = Math.sin(t * 2.3) * 6;
    const keyP = e3(cl(t / 0.55));
    g.save();
    g.translate(540, 330 + bob);
    g.scale(0.88 + 0.12 * keyP, 0.88 + 0.12 * keyP);

    // Key bow (ring on left)
    K.blob(g, -220, 0, 118, C.mustard, { border: 12 });
    K.blob(g, -220, 0, 56, C.steel, { border: 6, bc: C.white });

    // Key shaft
    K.note(g, 90, 0, 430, 56, C.mustard, { border: 10, r: 16 });
    // Key teeth
    K.note(g, 190, 58, 52, 92, C.mustard, { border: 9, r: 10 });
    K.note(g, 275, 72, 52, 120, C.mustard, { border: 9, r: 10 });
    g.restore();

    // Summary stack
    const p1 = ob(cl((t - 0.65) / 0.4));
    if (p1 > 0.01) {
      K.tag(g, 'VOJTA + BOMBIERI–LANG + FALTINGS', 540, 575, 890, 96, C.violet, 42, { sc: p1, border: 10 });
    }

    // Stamped status: proofs posted 14 Dec, computer-checked
    const p2 = ob(cl((t - 1.65) / 0.35));
    if (p2 > 0.01) {
      K.note(g, 540, 745, 780, 124, C.coral, { sc: p2, rot: -0.025, border: 13 });
      K.txt(g, 'As of 24 Dec: proofs posted 14 Dec,', 540, 722, 26, C.dark, { sc: p2, rot: -0.025 });
      K.txt(g, 'computer-checked; match open; no peer review', 540, 762, 26, C.dark, { sc: p2, rot: -0.025 });
    }

    const p3 = cl((t - 2.3) / 0.4);
    K.txt(g, '12 LEAN FILES FORMALIZE THE STATEMENTS ONLY', 540, 915, 36, C.grey, { a: p3 });
  };
})();
