// kit.js: dark brushed-steel tools_v2 family — flat saturated die-cut cards with cream border,
// hard offset shadow, heavy crisp type, straight strokes, machined steel doors & geometric icons. Pure in time.
(() => {
  const W = 1080, H = 1350, TAU = Math.PI * 2, hh = FK.hash;
  const C = {
    ink: '#f4f1ea', dark: '#0e0f12', paper: '#efe9dc',
    orange: '#ff5a1f', cobalt: '#1f43c9', mustard: '#f2c230',
    green: '#2fb36d', coral: '#ff6f61', forest: '#1d4a38',
    oxblood: '#7b1e2b', violet: '#6a3fd0', sky: '#8fc4e8',
    grey: '#9a968c', white: '#f7f4ec', steel: '#1a1b1f',
    slate: '#26282e', recess: '#141519'
  };
  const LIGHT = new Set([C.paper, C.white, C.mustard, C.sky, C.coral, C.green, C.orange, C.ink, C.grey]);
  const LIFT = { [C.cobalt]: '#7f9bff', [C.violet]: '#a98bff', [C.forest]: '#58c08f', [C.oxblood]: '#e0707e' };
  let STEEL = null, SURF = [];

  function steel() {
    const c = FK.mk(W, H), g = c.getContext('2d');
    g.fillStyle = C.steel;
    g.fillRect(0, 0, W, H);
    for (let i = 0; i < 1700; i++) {
      const y = hh(i, 1) * H, x = hh(i, 2) * W, l = 120 + hh(i, 3) * 700, a = .015 + .05 * hh(i, 4);
      g.strokeStyle = hh(i, 5) > .5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a * 2})`;
      g.lineWidth = 1 + hh(i, 6) * 1.5;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y); g.stroke();
    }
    const v = g.createRadialGradient(W / 2, 520, 300, W / 2, 520, 1000);
    v.addColorStop(0, 'rgba(0,0,0,0)');
    v.addColorStop(1, 'rgba(0,0,0,.55)');
    g.fillStyle = v; g.fillRect(0, 0, W, H);
    return c;
  }

  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };

  function stroke(g, pts, w, col, p = 1, id = 0, o = {}) {
    if (p <= 0) return;
    let tot = 0;
    for (let i = 1; i < pts.length; i++) tot += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    let lim = tot * Math.min(1, p);
    g.save();
    g.globalAlpha *= o.a ?? 1;
    g.lineCap = o.cap || 'round';
    g.lineJoin = 'round';
    g.strokeStyle = LIFT[col] || col;
    g.lineWidth = w;
    if (o.dash) g.setLineDash(o.dash);
    g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      if (L <= lim) { g.lineTo(pts[i][0], pts[i][1]); lim -= L; }
      else {
        const f = lim / L;
        g.lineTo(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f);
        break;
      }
    }
    g.stroke(); g.restore();
  }

  const line = (g, x0, y0, x1, y1, w, col, p = 1, id = 0, o) => stroke(g, [[x0, y0], [x1, y1]], w, col, p, id, o);

  function note(g, x, y, w, h, fill, o = {}) {
    const r = o.r ?? 22, b = fill ? (o.border ?? 10) : 0, rot = o.rot || 0, sc = o.sc ?? 1;
    if (sc <= 0.001) return;
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc); g.globalAlpha *= o.a ?? 1;
    if (fill) {
      g.fillStyle = 'rgba(0,0,0,.5)';
      rr(g, -w / 2 - b + 10, -h / 2 - b + 13, w + 2 * b, h + 2 * b, r + b); g.fill();
      g.fillStyle = o.bc || '#f7f4ec';
      rr(g, -w / 2 - b, -h / 2 - b, w + 2 * b, h + 2 * b, r + b); g.fill();
      g.fillStyle = fill;
      rr(g, -w / 2, -h / 2, w, h, r); g.fill();
      if (LIGHT.has(fill)) SURF.push([x - w * sc / 2, y - h * sc / 2, x + w * sc / 2, y + h * sc / 2]);
    } else {
      g.strokeStyle = o.scol || C.ink;
      g.lineWidth = o.lw ?? 6;
      if (o.dash) g.setLineDash(o.dash);
      rr(g, -w / 2, -h / 2, w, h, r); g.stroke();
    }
    g.restore();
  }

  function txt(g, s, x, y, px, col = C.ink, o = {}) {
    const on = SURF.some(([a, b, c, d]) => x >= a && x <= c && y - px * .3 >= b && y - px * .3 <= d);
    if (col === C.ink && on) col = C.dark;
    else if (!on && LIFT[col]) col = LIFT[col];
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.sc ?? 1, o.sc ?? 1);
    g.font = `${o.w || 900} ${px}px ${o.f || 'Inter, sans-serif'}`;
    g.textAlign = o.al || 'center';
    g.textBaseline = o.bl || 'alphabetic';
    g.globalAlpha *= o.a ?? 1;
    g.fillStyle = col;
    g.fillText(s, 0, 0);
    g.restore();
  }

  const ink = col => (LIGHT.has(col) ? C.dark : C.white);

  function tag(g, s, x, y, w, h, fill, px, o = {}) {
    note(g, x, y, w, h, fill, o);
    const sc = o.sc ?? 1;
    if (sc <= 0.001) return;
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(sc, sc); g.globalAlpha *= o.a ?? 1;
    const c = o.tc || (fill ? ink(fill) : C.ink);
    const sv = SURF; SURF = [];
    txt(g, s, 0, px * .35, px, c, { f: o.f, w: o.w });
    SURF = sv;
    g.restore();
  }

  // Crisp geometric goat icon (horned head silhouette)
  function goatIcon(g, x, y, sc = 1, col = C.coral) {
    g.save();
    g.translate(x, y);
    g.scale(sc, sc);
    // Horns
    g.strokeStyle = C.paper;
    g.lineWidth = 8;
    g.lineCap = 'round';
    g.beginPath(); g.moveTo(-16, -24); g.quadraticCurveTo(-34, -52, -48, -42); g.stroke();
    g.beginPath(); g.moveTo(16, -24); g.quadraticCurveTo(34, -52, 48, -42); g.stroke();
    // Ears
    g.fillStyle = col;
    g.beginPath(); g.ellipse(-34, -14, 15, 7, -0.35, 0, TAU); g.fill();
    g.beginPath(); g.ellipse(34, -14, 15, 7, 0.35, 0, TAU); g.fill();
    // Head
    g.beginPath();
    g.moveTo(-26, -24);
    g.lineTo(26, -24);
    g.lineTo(18, 22);
    g.lineTo(0, 32);
    g.lineTo(-18, 22);
    g.closePath();
    g.fill();
    // Beard
    g.fillStyle = C.paper;
    g.beginPath();
    g.moveTo(-8, 28); g.lineTo(8, 28); g.lineTo(0, 48); g.closePath(); g.fill();
    // Eyes
    g.fillStyle = C.dark;
    g.beginPath(); g.arc(-10, -4, 4.5, 0, TAU); g.fill();
    g.beginPath(); g.arc(10, -4, 4.5, 0, TAU); g.fill();
    g.restore();
  }

  // Crisp geometric car icon (side silhouette)
  function carIcon(g, x, y, sc = 1, col = C.green) {
    g.save();
    g.translate(x, y);
    g.scale(sc, sc);
    g.fillStyle = col;
    // Lower body
    rr(g, -46, -4, 92, 26, 8); g.fill();
    // Cabin
    g.beginPath();
    g.moveTo(-28, -4); g.lineTo(-16, -26); g.lineTo(18, -26); g.lineTo(32, -4);
    g.closePath(); g.fill();
    // Windshield
    g.fillStyle = C.dark;
    g.beginPath();
    g.moveTo(-20, -6); g.lineTo(-12, -21); g.lineTo(14, -21); g.lineTo(23, -6);
    g.closePath(); g.fill();
    // Wheels
    [-26, 26].forEach(wx => {
      g.fillStyle = C.dark;
      g.beginPath(); g.arc(wx, 22, 12, 0, TAU); g.fill();
      g.fillStyle = C.paper;
      g.beginPath(); g.arc(wx, 22, 5, 0, TAU); g.fill();
    });
    g.restore();
  }

  // Machined steel door card with optional open progress (0=closed, 1=open revealing prize='goat'|'car')
  function door(g, x, y, w, h, num, o = {}) {
    const accent = o.accent || C.mustard;
    const open = FK.clamp(o.open ?? 0);
    const prize = o.prize || null;
    const bc = o.bc || '#f7f4ec';
    const alpha = o.a ?? 1;

    g.save();
    g.globalAlpha *= alpha;

    // Outer frame (recessed interior when door opens)
    note(g, x, y, w, h, open > 0.02 ? C.recess : C.slate, { border: o.border ?? 10, r: 22, bc });

    // Prize behind door when opening
    if (open > 0.05 && prize) {
      g.save();
      g.beginPath(); rr(g, x - w / 2, y - h / 2, w, h, 22); g.clip();
      const reveal = FK.clamp((open - 0.1) / 0.6);
      g.globalAlpha *= reveal;
      if (prize === 'goat') {
        goatIcon(g, x, y - 22, 1.08, C.coral);
        txt(g, 'GOAT', x, y + 86, 44, C.coral);
      } else if (prize === 'car') {
        carIcon(g, x, y - 16, 1.15, C.green);
        txt(g, 'CAR', x, y + 86, 44, C.green);
      }
      g.restore();
    }

    // Swinging door leaf (hinged on left edge)
    const leafW = Math.max(0, w * (1 - open * 0.88));
    if (leafW > 8) {
      g.save();
      const lx = x - w / 2;
      const ly = y - h / 2;
      g.fillStyle = C.slate;
      rr(g, lx, ly, leafW, h, 18); g.fill();

      // Subtle steel panel bevel
      if (leafW > 40) {
        g.strokeStyle = 'rgba(244,241,234,0.14)';
        g.lineWidth = 4;
        rr(g, lx + 16, ly + 44, leafW - 32, h - 66, 10); g.stroke();
      }

      // Top colored accent bar
      g.fillStyle = accent;
      rr(g, lx + 14, ly + 14, Math.max(8, leafW - 28), 20, 7); g.fill();

      // Door handle on right side of leaf
      if (leafW > 54) {
        g.fillStyle = C.paper;
        g.beginPath();
        g.arc(lx + leafW - 24, y + 10, 9, 0, TAU);
        g.fill();
      }

      // Bold door number (scales horizontally with leaf swing)
      if (open < 0.72) {
        g.save();
        g.translate(lx + leafW / 2, y + 42);
        g.scale(1 - open * 0.85, 1);
        txt(g, String(num), 0, 0, o.numPx || 120, C.white);
        g.restore();
      }
      g.restore();
    }

    // Top mini-label pill if provided
    if (o.label) {
      const lw = o.labelW || Math.min(w + 10, 224);
      tag(g, o.label, x, y - h / 2 - 44, lw, 52, o.labelFill || accent, 28, { border: 6, r: 12 });
    }

    g.restore();
  }

  // Clean probability bracket under a horizontal span [x0..x1]
  function bracket(g, x0, x1, y, drop, col, lw = 7) {
    const mid = (x0 + x1) / 2;
    g.save();
    g.strokeStyle = col;
    g.lineWidth = lw;
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.beginPath();
    g.moveTo(x0, y);
    g.lineTo(x0, y + drop);
    g.lineTo(x1, y + drop);
    g.lineTo(x1, y);
    g.moveTo(mid, y + drop);
    g.lineTo(mid, y + drop + 22);
    g.stroke();
    g.restore();
  }

  window.KIT = {
    W, H, C, TAU, stroke, line, note, txt, tag, ink,
    door, bracket, goatIcon, carIcon,
    bg: () => (STEEL = STEEL || steel()),
    setT() { SURF = []; }
  };
})();
