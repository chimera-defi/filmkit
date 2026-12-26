// s04.js: Exact 3-case visual proof — You pick Door 1; switching wins in 2 of the 3 equally likely cases.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s04 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'outBack') => FK.prog(t, a, b, e);

    K.tag(g, 'ALL 3 EQUALLY LIKELY CASES', 540, 100, 860, 82, C.slate, 44, { border: 7, r: 18, tc: C.ink });

    // Subtle column headers above the 3 door chips
    K.txt(g, 'PICK', 300, 194, 32, C.orange);
    K.txt(g, 'DOOR 2', 450, 194, 32, 'rgba(244,241,234,0.65)');
    K.txt(g, 'DOOR 3', 600, 194, 32, 'rgba(244,241,234,0.65)');

    // carPos: 0, 1, or 2 (player always picked Door 1 = index 0)
    const cases = [
      { label: 'CASE 1', car: 0, opened: 2, outcome: 'STAY', col: C.orange, at: 0.15 },
      { label: 'CASE 2', car: 1, opened: 2, outcome: 'SWITCH', col: C.green, at: 0.95 },
      { label: 'CASE 3', car: 2, opened: 1, outcome: 'SWITCH', col: C.green, at: 1.75 },
    ];

    const ys = [292, 488, 684];
    const chipXs = [300, 450, 600];

    cases.forEach((cs, idx) => {
      const sc = P(cs.at, cs.at + 0.35, 'outBack');
      const y = ys[idx];
      if (sc <= 0.01) return;

      K.note(g, 540, y, 940, 158, C.slate, { sc, border: 8, r: 20 });
      K.txt(g, cs.label, 150, y + 15, 38, C.ink, { sc });

      for (let d = 0; d < 3; d++) {
        const cx = chipXs[d];
        const isCar = d === cs.car;
        const isOpened = d === cs.opened;
        const isPick = d === 0;
        const fill = isCar ? C.green : isOpened ? C.recess : C.steel;

        g.save();
        g.translate(cx, y);
        g.scale(sc, sc);
        g.fillStyle = fill;
        g.beginPath(); g.roundRect(-64, -54, 128, 108, 14); g.fill();
        g.strokeStyle = isPick ? C.orange : isCar ? C.white : 'rgba(244,241,234,0.22)';
        g.lineWidth = isPick ? 7 : 3;
        g.stroke();

        if (isCar) {
          K.carIcon(g, 0, -12, 0.82, C.dark);
          K.txt(g, 'CAR', 0, 42, 32, C.dark);
        } else if (isOpened) {
          K.goatIcon(g, 0, -14, 0.78, C.coral);
          K.txt(g, 'OPEN', 0, 42, 32, C.coral);
        } else {
          K.goatIcon(g, 0, -6, 0.78, C.coral);
        }
        g.restore();
      }

      // Verdict pill on right
      K.tag(g, cs.outcome, 840, y, 300, 96, cs.col, 44, { sc, border: 6, r: 14 });
    });

    // Bottom tally
    const tPop = P(2.4, 2.85, 'outBack');
    if (tPop > 0.01) {
      K.tag(g, 'SWITCH WINS 2 OF 3', 540, 896, 840, 108, C.green, 54, { sc: tPop, border: 9, r: 20 });
    }
  };
})();
