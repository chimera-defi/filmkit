// l08.js: Classic conditional algorithms drop "if ERH"; Miller and Shanks-Tonelli (November) become UNCONDITIONAL, Buchmann (December) stays conditional on the statement match (still open).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.l08 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack;
    K.dust(g, t, 40);

    K.tag(g, 'IF ERH HOLDS  ·  THE PAYOFF', 540, 118, 820, 84, C.cobalt, 42, { border: 10 });

    const rows = [
      { y: 325, title: 'Miller Primality Test',    sub: 'Fast deterministic prime check',  flipAt: 1.05, since: 'since November' },
      { y: 560, title: 'Shanks–Tonelli',           sub: 'Square roots modulo a prime',     flipAt: 1.75, since: 'since November' },
      { y: 795, title: 'Buchmann Algorithm',       sub: 'Subexponential class groups',      flipAt: 2.45, match: true },
    ];

    rows.forEach((r, i) => {
      const enter = ob(cl((t - i * 0.2) / 0.36));
      if (enter <= 0.01) return;
      const flipped = t >= r.flipAt;
      const pulse = flipped && t - r.flipAt < 0.35 ? 1 + 0.045 * Math.sin(((t - r.flipAt) / 0.35) * Math.PI) : 1;

      K.note(g, 540, r.y, 900, 182, C.paper, { sc: enter * pulse, border: 11, rot: (i % 2 === 0 ? -0.01 : 0.01) });
      K.txt(g, r.title, 340, r.y - 8, 44, C.dark, { sc: enter * pulse });
      K.txt(g, r.sub, 340, r.y + 44, 30, C.steel, { sc: enter * pulse });

      // Status pill on right side of card
      const pillCol = flipped && !r.match ? C.green : C.mustard;
      const pillTxt = flipped ? (r.match ? 'IF MATCH HOLDS' : 'UNCONDITIONAL') : 'IF ERH';
      K.tag(g, pillTxt, 810, r.since && flipped ? r.y - 26 : r.y, 290, 84, pillCol, flipped ? 28 : 38, { sc: enter * pulse, border: 7, r: 14 });
      if (r.since && flipped) K.txt(g, r.since, 810, r.y + 66, 30, C.steel, { sc: enter * pulse });
    });

    K.txt(g, '(COMPUTER-CHECKED; STATEMENT MATCH STILL OPEN)', 540, 955, 30, C.grey, { a: cl((t - 2.9) / 0.4) });
  };
})();
