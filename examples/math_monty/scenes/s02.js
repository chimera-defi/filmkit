// s02.js: Beat 2 — Host opens Door 3 (goat). The 2/3 probability doesn't vanish; it collapses onto Door 2.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.s02 = (g, t, K) => {
    const C = K.C, P = (a, b, e = 'out3') => FK.prog(t, a, b, e);

    // Header pill
    K.tag(g, 'HOST KNOWS WHERE THE GOAT IS', 540, 102, 870, 78, C.slate, 38, { border: 7, r: 18, tc: C.mustard });

    const open3 = P(1.2, 2.05, 'out3');
    const collapse = P(2.2, 3.05, 'inOut3');
    const switched = collapse > 0.85;

    const xs = [200, 540, 880];
    const cy = 408, dw = 220, dh = 286;

    // Door 1: YOUR PICK
    K.door(g, xs[0], cy, dw, dh, 1, {
      accent: C.orange,
      label: 'YOUR PICK',
      labelFill: C.orange,
      labelW: 204,
      numPx: 112,
    });

    // Door 2: Unopened -> SWITCH (turns green as 2/3 collapses onto it)
    const d2Accent = switched ? C.green : C.mustard;
    K.door(g, xs[1], cy, dw, dh, 2, {
      accent: d2Accent,
      label: switched ? 'SWITCH' : null,
      labelFill: C.green,
      labelW: 196,
      numPx: 112,
    });

    // Door 3: Host opens to reveal GOAT
    K.door(g, xs[2], cy, dw, dh, 3, {
      accent: open3 > 0.1 ? C.coral : C.mustard,
      open: open3,
      prize: 'goat',
      label: open3 > 0.35 ? 'GOAT!' : null,
      labelFill: C.coral,
      labelW: 176,
      numPx: 112,
      a: 1 - 0.18 * collapse,
    });

    // Door 1 stays 1/3
    K.tag(g, '1/3', xs[0], 680, 168, 86, C.orange, 54, { border: 8, r: 16 });

    // Collapsing 2/3 bracket: spans Doors 2+3 [430..990] -> collapses onto Door 2 [430..650]
    const bx0 = 430;
    const bx1 = 990 - (990 - 650) * collapse;
    const bMid = (bx0 + bx1) / 2;
    const bCol = switched ? C.green : C.mustard;
    K.bracket(g, bx0, bx1, 574, 28, bCol, 8);

    // Impact ring when 2/3 lands on Door 2
    if (t >= 3.0 && t < 3.65) {
      const rp = (t - 3.0) / 0.65;
      g.save();
      g.strokeStyle = `rgba(47,179,109,${(1 - rp) * 0.9})`;
      g.lineWidth = 10 * (1 - rp) + 2;
      g.beginPath(); g.arc(540, 680, 56 + rp * 95, 0, K.TAU); g.stroke();
      g.restore();
    }

    const pop2 = switched ? 1 + 0.08 * (1 - P(3.0, 3.45, 'outBack')) : 1;
    K.tag(g, '2/3', bMid, 680, 190, 88, bCol, 58, { sc: pop2, border: 9, r: 16 });

    // Door 3 shows 0% once eliminated
    const zPop = P(2.4, 2.8, 'outBack');
    if (zPop > 0.01) {
      K.tag(g, '0%', xs[2], 680, 136, 76, C.recess, 44, { sc: zPop, border: 6, r: 14, tc: C.coral, bc: C.coral });
    }

    // Bottom Stay vs Switch summary bar
    const barPop = P(3.2, 3.65, 'outBack');
    if (barPop > 0.01) {
      K.tag(g, 'STAY: 1/3', 280, 882, 370, 114, C.orange, 50, { sc: barPop, border: 9, r: 20 });
      K.txt(g, 'vs', 540, 898, 44, C.ink, { a: barPop });
      K.tag(g, 'SWITCH: 2/3', 800, 882, 390, 114, C.green, 50, { sc: barPop, border: 9, r: 20 });
    } else {
      K.txt(g, 'The 2/3 does not disappear', 540, 895, 44, 'rgba(244,241,234,0.8)');
    }
  };
})();
