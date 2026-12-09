// s04.js: Exact 3-case visual proof — You pick Door 1; switching wins in 2 of the 3 equally likely cases.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s04 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'outBack') => FK.prog(t, a, b, e);

    K.tag(g, 'ALL 3 EQUALLY LIKELY CASES', 540, 100, 820, 78, C.slate, 40, { border: 7, r: 18, tc: C.ink });

    // Subtle column headers above the 3 door chips
    K.txt(g, 'PICK (1)', 305, 194, 24, C.orange);
    K.txt(g, 'DOOR 2', 445, 194, 24, 'rgba(244,241,234,0.65)');
    K.txt(g, 'DOOR 3', 585, 194, 24, 'rgba(244,241,234,0.65)');

    // carPos: 0, 1, or 2 (player always picked Door 1 = index 0)
    const cases = [
      { label: 'CASE 1', car: 0, opened: 2, outcome: 'STAY WINS', col: C.orange, at: 0.15 },
      { label: 'CASE 2', car: 1, opened: 2, outcome: 'SWITCH WINS', col: C.green, at: 0.95 },
      { label: 'CASE 3', car: 2, opened: 1, outcome: 'SWITCH WINS', col: C.green, at: 1.75 },
    ];

    const ys = [302, 492, 682];
    const chipXs = [305, 445, 585];

    cases.forEach((cs, idx) => {
      const sc = P(cs.at, cs.at + 0.35, 'outBack');
      const y = ys[idx];
      if (sc <= 0.01) return;

      K.note(g, 540, y, 940, 148, C.slate, { sc, border: 8, r: 20 });
      K.txt(g, cs.label, 152, y + 14, 34, C.ink, { sc });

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
        g.beginPath(); g.roundRect(-54, -48, 108, 96, 12); g.fill();
        g.strokeStyle = isPick ? C.orange : isCar ? C.white : 'rgba(244,241,234,0.22)';
        g.lineWidth = isPick ? 6 : 3;
        g.stroke();

        if (isCar) {
          K.carIcon(g, 0, -12, 0.70, C.dark);
          K.txt(g, 'CAR', 0, 38, 22, C.dark);
        } else if (isOpened) {
          K.txt(g, 'OPEN', 0, -4, 22, C.coral);
          K.txt(g, 'GOAT', 0, 26, 22, 'rgba(255,111,97,0.75)');
        } else {
          K.txt(g, 'GOAT', 0, 10, 26, 'rgba(244,241,234,0.65)');
        }
        g.restore();
      }

      // Verdict pill on right
      K.tag(g, cs.outcome, 822, y, 296, 86, cs.col, 34, { sc, border: 6, r: 14 });
    });

    // Bottom tally
    const tPop = P(2.4, 2.85, 'outBack');
    if (tPop > 0.01) {
      K.tag(g, 'Switch wins 2 out of 3 cases', 540, 892, 820, 102, C.green, 48, { sc: tPop, border: 9, r: 20 });
    }
  };
})();
