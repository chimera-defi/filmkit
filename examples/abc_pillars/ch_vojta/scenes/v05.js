// v05.js: Higher dimensions — Bombieri-Lang on "general type" surfaces.
(() => {
  window.SCENES = window.SCENES || {};
  window.SCENES.v05 = (g, t, K) => {
    const C = K.C, cl = FK.clamp, ob = FK.ease.outBack, e3 = FK.ease.out3;
    K.dust(g, t, 40);

    K.tag(g, 'HIGHER DIMENSIONS  ·  GENERAL TYPE', 540, 120, 860, 82, C.steel, 40, { bc: C.green, border: 9, tc: C.green });

    // Isometric 3D-like curved surface wireframe
    const cx = 540, cy = 480;
    const drawP = e3(cl(t / 0.8));
    g.save();
    g.translate(cx, cy);
    // Surface backing plate
    K.note(g, 0, 0, 860, 520, '#13241e', { bc: C.green, border: 10, r: 28 });

    // Perspective saddle/surface grid
    const cols = 9, rows = 7;
    const proj = (u, v) => {
      const x = (u - 0.5) * 660 + (v - 0.5) * 140;
      const z = Math.sin(u * Math.PI * 1.4 + t * 0.6) * Math.cos(v * Math.PI * 1.1) * 58;
      const y = (v - 0.5) * 280 - z;
      return [x, y];
    };
    g.strokeStyle = 'rgba(47,179,109,0.55)';
    g.lineWidth = 4;
    for (let r = 0; r <= rows; r++) {
      g.beginPath();
      for (let c = 0; c <= cols; c++) {
        const [px, py] = proj((c / cols) * drawP, r / rows);
        if (c === 0) g.moveTo(px, py); else g.lineTo(px, py);
      }
      g.stroke();
    }
    for (let c = 0; c <= cols; c++) {
      g.beginPath();
      for (let r = 0; r <= rows; r++) {
        const [px, py] = proj(c / cols, (r / rows) * drawP);
        if (r === 0) g.moveTo(px, py); else g.lineTo(px, py);
      }
      g.stroke();
    }

    // Proper subvariety (a bold orange curve slicing across the surface)
    const subP = e3(cl((t - 1.1) / 0.7));
    if (subP > 0.01) {
      const pts = [];
      for (let i = 0; i <= 24; i++) {
        const u = (i / 24) * subP;
        const v = 0.25 + 0.5 * u + 0.12 * Math.sin(u * Math.PI * 2);
        pts.push(proj(u, v));
      }
      K.stroke(g, pts, 12, C.orange, 1);
    }

    // Rational points collapsing onto the subvariety curve
    const collapse = e3(cl((t - 1.7) / 0.9));
    for (let i = 0; i < 14; i++) {
      const u0 = FK.hash(i, 11) * 0.85 + 0.08;
      const v0 = FK.hash(i, 12) * 0.8 + 0.1;
      const vTgt = 0.25 + 0.5 * u0 + 0.12 * Math.sin(u0 * Math.PI * 2);
      const v = FK.lerp(v0, vTgt, collapse);
      const [px, py] = proj(u0, v);
      K.blob(g, px, py, 12, C.mustard, { border: 4 });
    }
    g.restore();

    // Bottom takeaway card
    const pBot = ob(cl((t - 2.3) / 0.4));
    if (pBot > 0.01) {
      K.tag(g, 'RATIONAL POINTS AREN\'T DENSE', 540, 855, 860, 114, C.green, 48, { sc: pBot });
    }
  };
})();
