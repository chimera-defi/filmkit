// The distance to 1 is proportional to the extra fraction in the exponent.
window.SCENES = window.SCENES || {};
window.SCENES.e16 = (g, t, K) => {
  const { ink, green, mustard, sky } = K.C;
  const steps = [[1, '1.5', sky], [9, '1.1', mustard], [99, '1.01', green]];
  const start = 145, end = 935, y = 630;
  const index = Number(t >= 1.65) + Number(t >= 2.95);
  const [n, power, color] = steps[index];
  K.tag(g, 'n = ' + n, 540, 200, 400, 126, color, 82);
  K.txt(g, power, 540, 490, 198, ink);
  K.line(g, start, y, end, y, 10, ink);
  K.line(g, start, y - 45, start, y + 45, 10, ink);
  K.txt(g, '1', start, y + 140, 80, ink);
  const x = start + (end - start) * 2 / (n + 1);
  K.line(g, start, y, x, y, 20, color);
  K.line(g, x, y, x, y - 64, 9, color);
  K.blob(g, x, y - 72, 21, color);
  K.txt(g, 'K grows', 540, 915, 86, mustard, { a: FK.prog(t, 3.35, 3.8, 'out3') });
};
