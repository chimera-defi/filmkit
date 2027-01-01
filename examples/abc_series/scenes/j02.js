// j02: 41 sheets (7x6 minus one), each stamped posted.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.j02 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C; const card = (x, y, s, id) => { g.save(); g.translate(x, y); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); K.txt(g, "3 + 125 = 128", 0, 16, 40, C.ink); g.restore(); }; card(190, 85, 1, 1 + 0); 
    let n = 0; for (let r = 0; r < 6; r++) for (let c = 0; c < 7; c++) { if (r === 5 && c === 6) continue; const i = n++, q = P(.2 + i * .035, .5 + i * .035, 'outBack'); if (q < .01) continue;
      const x = 160 + c * 127, y = 250 + r * 120; g.save(); g.translate(x, y + Math.sin(t * 2 + i) * 1.5); g.rotate(((i * 7) % 5 - 2) * .02); g.scale(q, q);
      K.note(g, 0, 0, 108, 94, C.white, { lw: 5, id: 800 + i, off: 5 }); K.txt(g, 'posted', 0, 10, 31, C.forest, { rot: -.2 }); g.restore(); }
    K.txt(g, '41', 330, 985, 96, C.ink, { a: P(1.8, 2.3, 'outBack') }); K.tag(g, 'proofs posted', 720, 950, 460, 90, C.green, 54, { sc: P(2.6, 3.1, 'outBack'), rot: .02, id: 860 });
  };
})();
