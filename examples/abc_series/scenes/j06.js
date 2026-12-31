// j06: person with ? over huge page stack; group card bubble.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.j06 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C; const card = (x, y, s, id) => { g.save(); g.translate(x, y); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); K.txt(g, "3 + 125 = 128", 0, 16, 40, C.ink); g.restore(); }; card(190, 85, 1, 1 + 0); 
    for (let i = 0; i < 14; i++) { const q = P(.1 + i * .06, .4 + i * .06, 'outBack'); if (q < .01) continue; const y = 960 - i * 38 * 1; g.save(); g.translate(660 + ((i * 37) % 5 - 2) * 8, y); g.scale(q, 1);
      K.note(g, 0, 0, 640, 46, i % 2 ? C.white : C.sky, { lw: 5, id: 1200 + i, off: 5 }); g.restore(); }
    const fp = P(.4, 1, 'outBack'); g.save(); g.translate(230, 800); g.scale(fp, fp);
    K.blob(g, 0, -130, 52, C.paper, { id: 1230 }); K.line(g, 0, -78, 0, 70, 14, C.ink, 1, 1231, { amp: 1.5 }); K.line(g, 0, 70, -45, 170, 14, C.ink, 1, 1232, { amp: 1.5 }); K.line(g, 0, 70, 45, 170, 14, C.ink, 1, 1233, { amp: 1.5 }); K.line(g, 0, -30, 60, -80, 14, C.ink, 1, 1234, { amp: 1.5 });
    K.txt(g, '?', 0, -230 + Math.sin(t * 3) * 6, 120, C.orange, { a: P(1, 1.4, 'out3') }); g.restore();
    const b = P(1.6, 2.2, 'outBack'); g.save(); g.translate(640, 300); g.scale(b, b); K.note(g, 0, 0, 760, 230, C.coral, { lw: 8, id: 1240 }); K.txt(g, 'no human', 0, -10, 90, C.ink); K.txt(g, 'understands', 0, 80, 90, C.ink); g.restore();
    K.tag(g, 'Human Math association', 700, 85, 620, 80, C.mustard, 46, { sc: P(2.6, 3.1, 'outBack'), rot: -.03, id: 1250 });
  };
})();
