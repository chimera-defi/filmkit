// s03.js: Beat 2 — 2/3 = 0.666… (second third adds to running sum).
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s03 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'outBack') => FK.prog(t, a, b, e);
    K.scoreBar(g, 2, '2/3');

    // Row 1: first third
    K.tag(g, '   1/3  =  0.333…', 540, 305, 820, 128, C.orange, 72, { border: 9, r: 20 });

    // Row 2: second third snaps in
    const sc2 = 0.88 + 0.12 * P(0, 0.26, 'outBack');
    K.tag(g, '+  1/3  =  0.333…', 540, 478, 820, 128, C.mustard, 72, { sc: sc2, border: 9, r: 20 });

    // Sum divider line
    K.line(g, 120, 588, 960, 588, 9, C.ink, 0.35 + 0.65 * FK.prog(t, 0, 0.4, 'out3'), 33);

    // Row 3: running sum locks at t = 0.45 s
    const sc3 = 0.82 + 0.18 * P(0.42, 0.78, 'outBack');
    const a3 = 0.35 + 0.65 * FK.prog(t, 0.35, 0.55, 'out3');
    K.tag(g, '2/3  =  0.666…', 540, 735, 880, 186, C.cobalt, 98, { sc: sc3, a: a3, border: 12, r: 24, tc: C.white });

    // Clear reinforcement note
    const aNote = FK.prog(t, 0.9, 1.3, 'out3');
    if (aNote > 0.01) K.txt(g, '3 + 3 = 6 in every place', 540, 922, 48, C.ink, { a: aNote });
  };
})();
