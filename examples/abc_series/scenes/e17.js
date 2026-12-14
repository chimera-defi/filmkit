// Build the power tower from the top, in evaluation order.
window.SCENES = window.SCENES || {};
window.SCENES.e17 = (g, t, K) => {
  const { ink, mustard, sky, green } = K.C;
  const reveal = start => FK.prog(t, start, start + .4, 'out3');
  K.txt(g, '12n+90', 665, 240, 104, ink, { al: 'left' });
  K.txt(g, '2', 594, 350, 144, green, { al: 'left', a: reveal(.7) });
  K.txt(g, '2', 455, 511, 206, sky, { al: 'left', a: reveal(1.45) });
  K.txt(g, '2', 278, 720, 282, mustard, { al: 'left', a: reveal(2.2) });
  K.txt(g, 'K =', 150, 720, 108, ink, { a: reveal(2.2) });
  K.tag(g, 'Too big to search', 540, 894, 832, 130, mustard, 78, { a: reveal(3.2) });
};
