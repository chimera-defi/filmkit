// j04: cheering person, speech bubble, reaction tag, crossed-out check.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.j04 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C; const card = (x, y, s, id) => { g.save(); g.translate(x, y); g.scale(s, s); K.note(g, 0, 0, 300, 90, C.mustard, { lw: 6, id }); K.txt(g, "3 + 125 = 128", 0, 16, 40, C.ink); g.restore(); }; card(190, 85, 1, 1 + 0); 
    const fp = P(.1, .8, 'outBack'), hop = Math.abs(Math.sin(t * 3)) * 10 * P(.8, 1, 'out3'); g.save(); g.translate(220, 740 - hop); g.scale(fp, fp);
    K.blob(g, 0, -150, 55, C.paper, { id: 1001 }); K.line(g, 0, -95, 0, 70, 14, C.ink, 1, 1002, { amp: 1.5 }); K.line(g, 0, 70, -50, 190, 14, C.ink, 1, 1003, { amp: 1.5 }); K.line(g, 0, 70, 50, 190, 14, C.ink, 1, 1004, { amp: 1.5 });
    K.line(g, 0, -50, -80, -150 - Math.sin(t * 8) * 10, 14, C.ink, 1, 1005, { amp: 1.5 }); K.line(g, 0, -50, 80, -150 + Math.sin(t * 8) * 10, 14, C.ink, 1, 1006, { amp: 1.5 }); g.restore();
    const b = P(.8, 1.4, 'outBack'); g.save(); g.translate(600, 330); g.scale(b, b); K.note(g, 0, 0, 720, 300, C.sky, { lw: 8, id: 1010 }); K.line(g, -220, 150, -330, 260, 14, C.ink, 1, 1011, { amp: 1 });
    K.txt(g, 'most', 0, -30, 100, C.ink); K.txt(g, 'significant day', 0, 80, 76, C.ink); g.restore();
    K.tag(g, 'reaction', 700, 700, 420, 90, C.mustard, 60, { sc: P(1.8, 2.3, 'outBack'), id: 1020, tc: C.ink });
    const cp = P(2.7, 3.3, 'out3'); K.txt(g, 'check', 760, 910, 80, C.grey, { a: P(2.6, 3, 'out3') }); K.cross(g, 760, 885, 110, 14, C.oxblood, cp, 1030);
  };
})();
