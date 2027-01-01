// filmkit helper verbs (needs rig; opt-in "verbs", make adds it): cell-free procedural motion for a subject sprite, one entry per verb
// in a one-shot test brief: ride (pedal bob, wheel turn, bell flick), hold (lift and hold), wave, look. FK.verbs.pose(name, t, o) is
// pure data (testable); FK.verbs.draw places the sprite from it. o: k (sprite scale), dir (1|-1), u (shot progress 0..1), W (frame width).
(() => {
  const FK = window.FK, TAU = Math.PI * 2, CRANK = 1.4;   // CRANK: pedal turns per second
  const ease = x => { x = FK.clamp(x); return x * x * (3 - 2 * x); };
  const POSE = {
    ride: (t, o) => ({ dx: o.dir * (FK.clamp(o.u ?? 0.5) - 0.5) * 0.3 * o.W, dy: -0.012 * o.h * (0.5 - 0.5 * Math.cos(2 * TAU * CRANK * t)), // two bobs per crank turn
      rot: o.dir * 0.012 * Math.sin(TAU * CRANK * t), wheel: o.dir * TAU * 1.9 * CRANK * FK.onTwos(t, 24), bell: FK.rig.flick(t, 3, { every: 1.7, dur: 0.4, p: 1 }) }),
    hold: (t, o) => { const e = ease(t / 0.9); return { dx: 0, dy: -0.03 * o.h * e + 0.002 * o.h * Math.sin(TAU * 0.5 * t), rot: -o.dir * 0.03 * e, sy: 1 + 0.02 * e }; },
    wave: t => ({ dx: 0, dy: 0, rot: 0.006 * Math.sin(TAU * 1.1 * t), arm: -0.045 + 0.04 * Math.sin(TAU * 2.2 * t) }),   // |rot| < 0.09 (rig.cut)
    look: t => ({ dx: 0, dy: 0, rot: 0, head: FK.rig.nod(t, { amp: 3.5, period: 2.4 }) }),
  };
  const poly = (w, h, [a, b, c, d]) => [[a * w, b * h], [c * w, b * h], [c * w, d * h], [a * w, d * h]];
  const draw = (g, id, x, y, t, o) => {
    const el = FK.img(id).el, w = el.naturalWidth, h = el.naturalHeight, p = POSE[o.motion](t, { ...o, h: o.h ?? h * o.k }), k = o.k;
    const base = { sx: o.dir * k, sy: k * (p.sy || 1) * (1 + FK.rig.breath(t)), rot: p.rot, form: o.form, fx: 0.5, fy: 1 };
    const X = x + p.dx, Y = y + p.dy;
    if (o.shadow) FK.shadow(g, X, y, o.shadow.w, o.shadow.h, { a: o.shadow.a });
    if (p.arm != null) FK.rig.cut(g, id, X, Y, base, [{ poly: poly(w, h, [0.58, 0.18, 1, 0.5]), pivot: [0.62 * w, 0.3 * h], rot: p.arm }]);
    else if (p.head != null) FK.rig.cut(g, id, X, Y, base, [{ poly: poly(w, h, [0.25, 0, 0.75, 0.24]), pivot: [0.5 * w, 0.22 * h], rot: p.head }]);
    else FK.sprite(g, id, X, Y, base);
    if (o.motion === 'ride' && Array.isArray(o.wheels) && o.wheels.length) { // spokes on the wheels and a bell ping; wheels = [[fx, fy, r]..] in sprite fractions (plan subject.wheels; none, none drawn)
      const at = (fx, fy) => [X + o.dir * (fx - 0.5) * w * k, Y - (1 - fy) * h * k];
      g.save(); g.strokeStyle = 'rgba(70,55,45,.55)'; g.lineWidth = 1.4;
      for (const wl of o.wheels) {
        if (!Array.isArray(wl)) continue;
        const [fx, fy, fr] = wl;
        if (!Number.isFinite(fx) || !Number.isFinite(fy) || !Number.isFinite(fr) || fr <= 0) continue;
        const [cx, cy] = at(fx, fy), r = fr * h * k; g.beginPath();
        for (let i = 0; i < 10; i++) { const q = p.wheel + i * TAU / 10; g.moveTo(cx + Math.cos(q) * r * 0.12, cy + Math.sin(q) * r * 0.12); g.lineTo(cx + Math.cos(q) * r * 0.92, cy + Math.sin(q) * r * 0.92); }
        g.stroke();
      }
      if (p.bell) { const [bx, by] = at(0.72, 0.52), s = Math.abs(p.bell) * 0.05 * h * k; g.strokeStyle = 'rgba(255,230,150,.9)'; g.lineWidth = 2.2; g.beginPath();
        g.arc(bx, by, s * 1.4, -2.6, -1.4); g.moveTo(bx + s * 2.1, by - s * 0.2); g.arc(bx, by, s * 2.1, -2.4, -1.6); g.stroke(); }
      g.restore();
    }
  };
  FK.verbs = { names: Object.keys(POSE), pose: (name, t, o) => POSE[name](t, o), draw };
})();
