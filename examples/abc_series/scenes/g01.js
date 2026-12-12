// Four equal steps on a single axis before introducing i.
window.SCENES = window.SCENES || {};
window.SCENES.g01 = (g, t, K) => {
  const { ink, mustard } = K.C;
  const x = 132, step = 200, y = 585;
  K.arrow(g, 65, y, 1020, y, 10, ink, 1);
  for (let i = 0; i <= 4; i++) {
    const at = x + i * step;
    K.line(g, at, y - 32, at, y + 32, 10, ink);
    K.txt(g, String(i), at, y + 165, 112, ink);
  }
  const pos = Math.max(0, Math.min(4, (t - .85) / .95));
  const hop = Math.abs(Math.sin(Math.PI * pos));
  K.blob(g, x + pos * step, y - 88 - 128 * hop, 44, mustard);
  K.txt(g, '+1', 540, 219, 118, mustard, { a: FK.prog(t, .7, 1, 'out3') });
};
