(() => { window.SCENES = window.SCENES || {};
  window.SCENES.i01 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.1) * 4;
    const rp = P(0, 1.2, 'out3');
    K.stroke(g, [[330, 900], [470, 760], [520, 560], [540, 440]], 150, C.grey, rp, 600, { amp: 2 });
    K.stroke(g, [[750, 900], [610, 760], [565, 560], [545, 440]], 150, C.grey, rp, 601, { amp: 2 });
    K.stroke(g, [[540, 880], [540, 700], [540, 470]], 14, C.white, P(.5, 1.5, 'out3'), 602, { amp: 1, dash: [40, 34] });
    const pp = P(1.2, 1.8, 'outBack');
    if (pp > .01) { g.save(); g.translate(560, 740); g.scale(pp, pp); g.fillStyle = C.ink; g.beginPath(); g.ellipse(0, 0, 130, 60, -.1, 0, 6.3); g.fill();
      K.circ(g, 0, 0, 132, 8, C.ink, 1, 603, { rx: 1 }); g.restore(); }
    const qp = P(.3, 1, 'outBack');
    if (qp > .01) K.txt(g, '?', 540, 410 + bob, 340 * qp, C.orange);
    const tp = P(2.2, 2.8, 'outBack'); if (tp > .01) K.tag(g, 'pothole', 800, 860, 340, 100, C.mustard, 58, { sc: tp, rot: .03, id: 604 });
  };
})();
