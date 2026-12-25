// t12: Proofs posted, checked; statement match open; no peer review (3 s). Status board with header and three staggered rows.
(() => { window.SCENES = window.SCENES || {};
  window.SCENES.t12 = function (g, t, K) {
    const P = (a, b, e) => FK.prog(t, a, b, e), C = K.C, bob = Math.sin(t * 2.0) * 4;
    const bp = P(0, .45, 'outBack');
    g.save();
    g.translate(540, 520 + bob);
    g.rotate(-.012);
    g.scale(.92 + .08 * bp, .92 + .08 * bp);
    g.globalAlpha = .85 + .15 * P(0, .2, 'out3');
    // Big white status board note
    K.note(g, 0, 0, 940, 860, C.white, { lw: 8, off: 11, id: 41 });
    // Mustard header band + divider
    g.fillStyle = C.mustard;
    g.fillRect(-468, -428, 936, 146);
    K.line(g, -470, -282, 470, -284, 7, C.ink, P(.1, .45, 'out3'), 42);
    K.txt(g, 'AS OF 24 DEC', 0, -334, 56, C.ink);
    // Subtle row dividers
    K.line(g, -430, -45, 430, -47, 4, C.grey, P(.55, .95, 'out3'), 43, { amp: 2, a: .55, one: true });
    K.line(g, -430, 185, 430, 183, 4, C.grey, P(1.15, 1.55, 'out3'), 44, { amp: 2, a: .55, one: true });
    const rows = [
      { label: 'Proofs posted 14 Dec', y: -158, ok: true,  t0: .32, ts: .62, id: 51 },
      { label: 'Computer check passed', y: 72,  ok: true,  t0: .92, ts: 1.22, id: 53 },
      { label: 'Statement match open',  y: 302, ok: false, t0: 1.52, ts: 1.82, id: 55 },
    ];
    rows.forEach((r, i) => {
      const rp = P(r.t0, r.t0 + .38, 'outBack');
      if (rp <= .01) return;
      const a = Math.min(1, rp * 3), dx = (1 - rp) * -28;
      K.txt(g, r.label, -418 + dx, r.y + 22, 56, C.ink, { al: 'left', a });
      K.rect(g, 345, r.y, 92, 92, 5, C.grey, P(r.t0 + .05, r.t0 + .35, 'out3'), 60 + i, { amp: 1.8, a: .55, one: true });
      const sp = P(r.ts, r.ts + .42, 'inOut3');
      if (r.ok) K.check(g, 348, r.y + 4, 42, 15, C.green, sp, r.id);
      else K.cross(g, 345, r.y, 38, 15, C.coral, sp, r.id);
    });
    // Closing coral pen underline under the last unchecked row to keep motion alive
    K.line(g, -418, 348, 175, 346, 9, C.coral, P(2.2, 2.82, 'out3'), 70, { amp: 3 });
    K.txt(g, 'No peer review found', 0, 396, 44, C.oxblood, { a: P(2.3, 2.8, 'out3') });
    g.restore();
  };
})();
