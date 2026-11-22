# Walk cycle from one image prompt (cost about $0.01)

Result: an 8-frame flipbook that walks with feet planted at any speed, bob and a swaying tail. Used for the fox in `film-verify`.

1. One sheet, one call (route.pick('image') = gpt-image-2). Give a character ref image if identity matters:
   `Gen().image('sheet', PROMPT, refs=[ref], size='16:9')` with PROMPT =
   "hand-painted <style>. A character animation walk-cycle sheet: the same <character>, side profile facing right, shown in 8 evenly spaced
   walk poses in a grid of 4 columns by 2 rows, reading left to right then top to bottom, one full walking stride cycle (contact, down,
   passing, up, then the other legs), each pose fully inside its own cell with clear space between cells, same size and same ground line in
   every cell, plain flat solid magenta #ff00ff background, no text, no numbers, no grid lines, no shadows".
   Look at it: the model draws one coherent cycle but may add a thin ground line (the tool erases it).
2. `python -m filmkit.cut.cells sheet.png assets/fox fox --cols 4 --rows 2 > cycle.json` keys the magenta, slices the cells,
   keeps one shared registration (feet on one baseline, no jitter between frames) and measures `stride` (px per full cycle:
   2 x planted front paw to rear paw). Paste the printed object into `manifest.json` under `cycles.fox`.
3. In a shot: `const w = FK.rig.walk(dist, {n: 8, stride, s, bob: 7 * s})`; draw `FK.rig.strips(g, 'fox', x, y - w.bob, {s, frame: w.frame,
   x1: .3, dy: u => 9 * s * u * u * Math.sin(2 * Math.PI * .9 * t + 2 * u)})` plus `FK.shadow` under it. `dist` is the world distance
   the fox has moved (derive it from the same position track that moves the sprite), never from time: a fox that slows, stops or
   speeds up then slows its feet with it, and a stop lands on a pose instead of a slide.
4. Check four consecutive frames at 30 fps from the close shot: planted feet stay put on the ground, no vertical seam, no fringe.
Traps seen: a 2-frame swap reads as a slide; ground-line removal must only touch the bottom rows (a body row can be as wide);
edge fringe needs the key colour unmixed (`key.py` does), not just clamped.
