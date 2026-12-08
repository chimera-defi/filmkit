// s05.js: Beat 4 (Payoff card) — Stay = 33.3% vs Switch = 66.7% with 2x odds stamp.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s05 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'out3') => FK.prog(t, a, b, e);

    K.tag(g, 'THE VERDICT', 540, 100, 520, 76, C.slate, 46, { border: 7, r: 18, tc: C.ink });

    // Machined bar chart backdrop plate
    K.note(g, 540, 466, 920, 544, C.slate, { border: 9, r: 22 });

    const baseY = 662;
    const hStay = 156;   // 1/3 scale
    const hSwitch = 312; // 2/3 scale (exact 2x height)

    // Dashed guide lines at 33.3% and 66.7%
    K.line(g, 118, baseY - hStay, 962, baseY - hStay, 3, 'rgba(244,241,234,0.22)', 1, 0, { dash: [12, 10] });
    K.line(g, 118, baseY - hSwitch, 962, baseY - hSwitch, 3, 'rgba(244,241,234,0.22)', 1, 0, { dash: [12, 10] });
    // Solid baseline
    K.line(g, 118, baseY, 962, baseY, 6, C.ink, 1);

    const pStay = P(0.15, 0.95, 'out3');
    const pSwitch = P(0.45, 1.4, 'out3');

    const bw = 236;
    const xStay = 330;
    const xSwitch = 750;

    // Left bar: STAY 33.3%
    const curStay = Math.max(8, hStay * pStay);
    g.save();
    g.fillStyle = C.white;
    g.beginPath(); g.roundRect(xStay - bw / 2 - 7, baseY - curStay - 7, bw + 14, curStay + 7, [18, 18, 0, 0]); g.fill();
    g.fillStyle = C.orange;
    g.beginPath(); g.roundRect(xStay - bw / 2, baseY - curStay, bw, curStay, [12, 12, 0, 0]); g.fill();
    g.restore();
    K.txt(g, '33.3%', xStay, baseY - curStay - 28, 62, C.orange);
    K.txt(g, 'STAY (1/3)', xStay, baseY + 52, 38, C.ink);

    // Right bar: SWITCH 66.7%
    const curSwitch = Math.max(8, hSwitch * pSwitch);
    g.save();
    g.fillStyle = C.white;
    g.beginPath(); g.roundRect(xSwitch - bw / 2 - 7, baseY - curSwitch - 7, bw + 14, curSwitch + 7, [18, 18, 0, 0]); g.fill();
    g.fillStyle = C.green;
    g.beginPath(); g.roundRect(xSwitch - bw / 2, baseY - curSwitch, bw, curSwitch, [12, 12, 0, 0]); g.fill();
    g.restore();
    K.txt(g, '66.7%', xSwitch, baseY - curSwitch - 28, 62, C.green);
    K.txt(g, 'SWITCH (2/3)', xSwitch, baseY + 52, 38, C.ink);

    // Impact ring + "2x ODDS" stamp
    if (t >= 1.6 && t < 2.25) {
      const rp = (t - 1.6) / 0.65;
      g.save();
      g.strokeStyle = `rgba(242,194,48,${(1 - rp) * 0.9})`;
      g.lineWidth = 10 * (1 - rp) + 2;
      g.beginPath(); g.arc(xSwitch, 495, 50 + rp * 110, 0, K.TAU); g.stroke();
      g.restore();
    }
    const stampPop = P(1.6, 2.0, 'outBack');
    if (stampPop > 0.01) {
      K.tag(g, '2× ODDS', xSwitch, 498, 224, 84, C.mustard, 46, { sc: stampPop, rot: -0.08, border: 8, r: 16 });
    }

    // Bottom payoff summary card
    const cardPop = P(1.1, 1.55, 'outBack');
    K.tag(g, 'Stay = 33.3%   vs   Switch = 66.7%', 540, 882, 930, 120, C.cobalt, 48, {
      sc: Math.max(0.92, cardPop),
      border: 10,
      r: 22,
      tc: C.white,
    });
  };
})();
