// l10.js: Closing beat (6s) — Modular clock face (mod p) with locked padlock (RSA & ECC safe) vs ERH/Artin/Dedekind (proofs posted 14 Dec, computer-checked).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l10 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 46);

    // Modular clock face on left-center
    const cx = 345, cy = 415, R = 215;
    const pClk = ob(cl(t / 0.45));
    K.blob(g, cx, cy, R * pClk, C.steel, { border: 12, bc: C.mustard });
    K.ring(g, cx, cy, (R - 22) * pClk, 5, C.grey, 0.55);

    // 12 clock ticks
    for (let k = 0; k < 12; k++) {
      const a = (k / 12) * K.TAU - Math.PI / 2;
      const x0 = cx + Math.cos(a) * (R - 42) * pClk;
      const y0 = cy + Math.sin(a) * (R - 42) * pClk;
      const x1 = cx + Math.cos(a) * (R - 18) * pClk;
      const y1 = cy + Math.sin(a) * (R - 18) * pClk;
      K.line(g, x0, y0, x1, y1, 7, k % 3 === 0 ? C.mustard : C.paper, 1);
    }
    // Rotating clock hand (mod p)
    const handA = t * 1.4 - Math.PI / 2;
    K.line(g, cx, cy, cx + Math.cos(handA) * 125 * pClk, cy + Math.sin(handA) * 125 * pClk, 11, C.orange, 1);
    K.blob(g, cx, cy, 16 * pClk, C.mustard, { border: 4 });
    K.txt(g, 'mod p', cx, cy + 92, 46, C.mustard, { sc: pClk });

    // Locked padlock on right
    const lx = 780, ly = 425;
    const pLock = ob(cl((t - 0.55) / 0.45));
    if (pLock > 0.01) {
      g.save();
      g.translate(lx, ly);
      g.scale(pLock, pLock);
      // Shackle
      g.strokeStyle = C.white;
      g.lineWidth = 24;
      g.beginPath();
      g.arc(0, -85, 74, Math.PI, 0);
      g.stroke();
      // Lock body
      K.note(g, 0, 30, 230, 200, C.green, { border: 12, r: 24 });
      K.txt(g, 'RSA', 0, 12, 54, C.dark);
      K.txt(g, '& ECC', 0, 72, 46, C.dark);
      g.restore();
    }

    // Bottom status stack
    const p1 = ob(cl((t - 1.4) / 0.4));
    if (p1 > 0.01) {
      K.tag(g, 'FINITE FIELDS  ·  ENCRYPTION SAFE', 540, 745, 880, 96, C.green, 42, { sc: p1, border: 10 });
    }
    const p2 = ob(cl((t - 2.2) / 0.4));
    if (p2 > 0.01) {
      K.tag(g, 'ERH · ARTIN · DEDEKIND: CHECKED, MATCH OPEN', 540, 895, 880, 96, C.violet, 34, { sc: p2, border: 10 });
      K.txt(g, 'As of 24 Dec · proofs posted 14 Dec · no peer review found', 540, 975, 31, C.grey, { sc: p2, a: p2 });
    }
  };
})();
