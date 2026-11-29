## Live web page (from SealDrop round 26: film lessons ported to a paper cut-out page)
What ported:
- Carry one object across a cut. A small procedural paper plane (3 flat polygons, warm-brown shadow copy, no filter) on a
  quadratic arc over the transition won 6/6 blind room-change pairs. A cause the eye can follow beats a bare slide.
- Layered depth on the move (wall -0.25, far view -0.5, objects +0.25 x depth, print +0.15 of the slide): the existing rAF
  loop sets each listed layer's own `translate` (px). Idle cost nil. Alone, judges could not see it on 6-frame strips; its
  `overflow: hidden` on the moving set did fix a real leak of the next room ahead of the wipe.
What did not port:
- Idle "one star" sway at 2-5 deg (12/12 ties: invisible at strip scale, and the page already bobs).
- Procedural steam: it reads as steam over open wall, as a smudge over a pale object, and as a "second mover" beside an actor
  (TASTE: exactly one thing moves). Held-room motion competes with what already moves.
- A slow camera push (a scaled SVG view costs phone frames; cut on perf). Pointer/tilt parallax: house rules, not built.
Traps:
- Never animate an inherited custom property on a container (`--tk` per frame): every descendant restyles. It cost 4 frames
  over 60 ms per room change on the phone profile; per-element translate brought it level with live.
- An animation with fill that animates the individual `translate` property overrides a static `translate:` rule. Measure each
  layer's rate in the browser (getBoundingClientRect at p~0.5) before trusting the CSS.
- Recipe keys belong in the generator (make_rooms.py), not hand-edited JSON. Validate them in the room checker and pin them with a test.
- Remove the carried object in land(), at the start of every go(), and on a superseded run. Check with 3 presses 250 ms apart,
  a hidden tab and reduced motion, asserting zero leftovers.
- Phone perf runs (DPR3, 4x CPU) are noisy under host load: run base/candidate as interleaved pairs, several times.
- Clearing a layer's inline `translate` in the frame a move lands counts as a layout shift (CLS 1.1 per walk). Park it at
  `translate: 0px` and clear it ~400 ms later. Measure CLS on a full walk, not only frame times.
Judging recipe: record real-time clips (Playwright recordVideo, 25 fps, key presses logged). Cut strips of 6 frames at the same
offsets from the press (T: over the transition; H: 1.2 s apart in the held room; S: one still). Put A above B with sides
randomised by seed. Use a fresh judge on a strong model with the art rules and a JSON verdict. Score touched vs untouched pairs separately:
touched must win, untouched must not lose. Write the bar before the first frame.
