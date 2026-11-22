// Example shot: procedural, so it renders before any art exists. Swap in plates and sprites from art/ (register
// them in manifest.json "images"), keep the camera and rig calls. API: docs/CANVAS.md in film-kit.
FK.shot({
  id: 'open', assets: [],
  draw(g, t, u, FK) {
    const cam = FK.camera(g, { x: 640, y: 360, zoom: FK.lerp(1, 1.15, FK.prog(t, 0, __SECONDS__, 'inOut3')), t });
    cam.layer(0, g => {                                              // sky, infinitely far
      const s = g.createLinearGradient(0, 0, 0, 720); s.addColorStop(0, '#9cc3e6'); s.addColorStop(1, '#f6dcc0');
      g.fillStyle = s; g.fillRect(-200, -200, 1680, 1120);
    });
    [[0.3, '#8fa6c8', 430], [0.6, '#6f9a6a', 520], [1, '#4d7a45', 600]].forEach(([d, c, y], i) => cam.layer(d, g => {
      g.fillStyle = c; g.beginPath(); g.moveTo(-300, 900);           // hills by depth: parallax 1 : 2 : 3
      for (let x = -300; x <= 1580; x += 40) g.lineTo(x, y - 40 * FK.noise(x / 300, i, 7));
      g.lineTo(1580, 900); g.fill();
    }));
    cam.layer(1, g => {                              // a breathing, blinking figure with a contact shadow
      const b = 1 + 3 * FK.rig.breath(t), k = FK.rig.blink(t, { seed: 1, first: 0.6, every: 1.5 });
      FK.shadow(g, 640, 600, 90, 18);
      g.fillStyle = '#e07a5f'; g.beginPath(); g.ellipse(640, 600 - 40 * b, 34, 40 * b, 0, 0, 7); g.fill();
      g.fillStyle = '#2b2a55'; [626, 654].forEach(x => g.fillRect(x - 3, 585 - 40 * b, 6, 8 * (1 - k)));
      FK.petals(g, t, { n: 18, seed: 2, rect: [0, 0, 1280, 720] });   // opt-in helper: manifest "helpers"
    });
    FK.grade(g, [{ mode: 'soft-light', c: '#ffd9a0', a: 0.25 }]); FK.vignette(g, 0.3);
  },
});
