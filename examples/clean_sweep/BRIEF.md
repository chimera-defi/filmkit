# Builder brief: CLEAN SWEEP code shots

You build code-made shots for a photoreal sci-fi trailer (1920x1080, 24 fps). Story and shot list: `STORY.md`. Timing:
`timeline.json` (frozen; never edit). Work only in `examples/clean_sweep/` of this worktree; run from that folder.

## Rules (all tasks)
- One file per shot: `tools/shots/<id>.py`. It imports `tools/lib.py` (frozen helpers; read it first, never edit it):
  ```python
  import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
  from lib import *
  def frame(t, n): ...   # returns float RGB array (1080, 1920, 3), values 0..1
  if __name__ == "__main__": render("<id>", frame)
  ```
  `python3 tools/shots/<id>.py` writes `out/seg/<id>.mp4` and asserts the frame count; `--still T` writes `review/<id>_T.jpg`.
- `frame(t, n)` is a pure function of t and n (seeded randomness only). Cache heavy loads at module level.
  A full shot must render in under 4 minutes on CPU (numpy/PIL; precompute what you can; work at half size and upscale
  if a layer is soft anyway).
- Inputs are only files already in `art/` (keys `k*.png`, clips `c*.mp4`, sheets). No network, no paid calls, no new
  images from any model. Shared helpers for your own shots may go in `tools/shots/_<task>_util.py`.
- Photoreal footage stays the star: overlays are thin, clean and modern (think a feature-film HUD, not a game UI).
  Every shot moves (camera push, drift or the effect itself); nothing holds still for more than 2 s.
- Text: only the strings given below, verbatim (spelling, capitals, punctuation). Words appear whole or are typed by a
  terminal; any typed line finishes inside 1 s. Big words use `FONT_BOLD`; terminals and HUD use `FONT_MONO`/`FONT_MONO_REG`.
- Finish every frame with `grain(img, n, 0.02)` and keep the picture bright: no section dim or grey at phone size.
- Check your own work: render stills at the times given per shot, open them (look at the images), fix what reads wrong,
  then render the full segments. Report in under 15 lines: files written, segment frame counts, the still paths, and
  anything you could not do. Do not commit.

## Task A: the drone (shots s01-s04)
- **s01** (4.5 s): `art/c01.mp4` (forward flight over the city, 1364x768, 141 frames; use frames 0..107 at 1:1, cover-fit
  to 1920x1080 with a slow 1.00->1.06 push) with the drone sprite `art/k02s.png` composited: it is on flat magenta
  (#ff00ff); key it out cleanly (no pink fringe: despill magenta at the edges). Drone seen from behind, centred a little
  below the middle, about 38 % of frame width, banking gently (+-4 degrees roll, slow sine) and bobbing (+-10 px). Add a
  faint motion-blurred spinning propeller disc at its tail (the key shows the prop). Caption from frame 0 to 3.8 s with
  `caption(img, "IT IS LOOKING FOR SOMEONE.", t, 0, 3.8, size=96, y=110)` (whole, never typed). Stills: 0.0, 2.0, 4.4.
- **s02** (2.5 s): side close of the drone `art/k02.png` (magenta key, despill) flying left-to-right over a
  background made from a frame of `art/c01.mp4` (frame 60), blurred hard (radius ~18) and streaming right-to-left fast
  (horizontal motion blur) so the drone reads as flying fast. Drone about 70 % of frame width at start, slight bob.
  From 0.8 s the camera pushes in (eased) onto the drone's two nose lenses (find their centres in `k02.png`
  yourself; they are the two dark round lenses in the black nose dome, roughly x 1150-1270, y 540-560 of the
  1672x941 key) until one lens fills the frame by 2.3 s; the last 0.2 s flares to bright cyan-white (the iris "opens").
  Stills: 0.0, 1.2, 2.0, 2.45.
- **s03** (3.5 s): the drone's view as an ASCII raster. Source: `art/k04.png` (top-down street, people, one orange robot)
  under a slow coded descent (zoom 1.0 -> 1.25 centred on the robot's area at about x 0.68, y 0.38 of the image,
  also panning gently). 0-0.15 s: continue the white-cyan flash from s02, fading. Then the frame is ASCII: monospace
  glyphs by luminance (" .:-=+*#%@"), cell about 10x18 px, glyphs tinted from the source colour but pushed toward
  cyan-green, dark background; a few horizontal scan bands sweep down. From 2.2 s to 3.4 s the ASCII resolves back
  into the real photo: cell size shrinks and glyphs dissolve into the image (photo fully clean by 3.4 s).
  Thin HUD corners and a small mono readout top-left (`ALT 212 M`, `SCAN MODE`) during ASCII. Stills: 0.3, 1.5, 2.8, 3.45.
- **s04** (6.5 s): drone POV scan on `art/k04.png`, continuing s03's last framing (same zoom 1.25 / centre) and moving
  on from it. HUD (thin, cyan-white, mono): reticle, altitude ticks, `TARGET SEARCH`. Three scans, each: a shutter
  "capture" (one-frame white tick), the camera zooms smoothly (about 0.45 s) onto the person, a circle draws on around
  them (0.25 s) with a mono tag beside it. Target 1 at 0.4 s: a pedestrian (pick one clearly visible person on the left
  half of k04, e.g. on the crosswalk) -> RED circle, tag `NO MATCH`. Target 2 at 2.0 s: another pedestrian elsewhere ->
  RED, `NO MATCH`. Target 3 at 3.6 s: the orange robot with the broom on the right sidewalk -> circle draws WHITE then
  turns GREEN at 4.3 s with a brief pulse, tag `TARGET ACQUIRED`. Hold on the robot with a slow push until 6.5 s; the
  last 0.3 s: the HUD fades and the frame pushes in a little faster (hand-off to the next shot). Circles about 3 px
  stroke, crisp, antialiased (draw at 2x and downsample). Zooms are digital crops of the key: keep the crop sharp
  (Lanczos/bicubic), add a slight "enhance" sharpening after each zoom settles. Print to stdout the target times and
  pixel centres you chose. Stills: 0.9, 2.5, 4.0, 4.6, 6.2.

## Task B: the robots and the truck (s06, s08, s10, s15)
- **s06** (5.0 s): `art/c06.mp4` (robot sweeping, 1364x768; use frames 0..119) cover-fit, slow push 1.0 -> 1.05. On the
  right third of the frame (x 1290..1880, y 120..960) a console panel: dark translucent glass (black at 55 % with a
  1 px cyan-white border and slight blur of the picture behind it), mono green-white text 22-24 px. It prints a Linux-like
  boot log fast (several lines per frame early, e.g. `[    0.000000] Linux version 6.8.0-jx7 ...`, `[  OK  ] Started
  Journal Service.`, `[  OK  ] Reached target Network.`, `mounting /dev/nvme0n1p2 ...`, `loading motor_ctl.ko`,
  `vision: lenses calibrated`, mix in a few hex lines; plausible, not readable at a glance, scrolling up), until 3.0 s.
  At 3.0 s the scrolling stops, the screen clears to a prompt `jx7@sweeper:~$ ` with a blinking block cursor; at 3.6 s the
  line `Time to make our move.` arrives typed fast (finishes by 4.2 s), in brighter white; the panel border flashes once.
  Stills: 0.5, 2.0, 3.3, 4.5.
- **s08** (4.5 s): `art/k08.png` (front close-up of the robot's head, two round black eye lenses in the black visor). The
  operator's beat: "the camera pans out to its face. Its eyes, black before, go through a rainbow gradient and change
  to white." Camera: starts tight on the visor (zoom ~1.5) and pulls out slowly to zoom ~1.08 by 4.5 s, slight drift.
  Find the two lens circles yourself (dark discs roughly centred near x 640 and x 1030, y 430 of the 1672x941 key,
  radius about 110-120 px; verify on a crop). Eyes: black 0-1.2 s (a faint specular glint only); 1.2-2.8 s a rainbow
  gradient that rotates/sweeps across each lens (full hue cycle, saturated, glowing, lens glass reflections kept);
  2.8-3.2 s the colour drains into bright white with bloom spilling onto the visor glass; white glow holds and breathes
  to the end. Light from the eyes tints the visor surround. Stills: 0.5, 1.6, 2.4, 3.0, 4.2.
- **s10** (4.5 s): `art/k10.png` (garbage truck facing camera, wide black front LED panel, amber roof light bar, chrome
  horns). Low-angle slow push-in 1.0 -> 1.12 toward the truck. The black front panel becomes an LED matrix display (find
  its quad yourself, roughly x 455..1060, y 220..510 of the 1672x941 key; follow its shape, mask to it): amber-orange LED
  dots on black, text scrolls right-to-left, large and readable: `ERROR NOTICED IN OPERATING SYSTEM` then
  `RUNNING REBOOT`, the second line held still and blinking from 2.8 s. Roof light bar strobes amber/red (additive glow
  over its location). Two horn blasts at 0.3 s and 1.6 s: each a camera shake (0.4 s decay) and a visible pressure ripple
  / heat shimmer above the horns. Caption, for viewers without sound, centred low:
  `caption(img, "ERROR NOTICED IN OPERATING SYSTEM. RUNNING REBOOT.", t, 0.2, 4.4, size=58, y=900)` is too wide for one
  line, so instead draw it as two whole lines with `text_layer(["ERROR NOTICED IN OPERATING SYSTEM.", "RUNNING REBOOT."], 64)`
  plus the same soft shadow as `caption` does, placed so its bottom is 150 px above the frame bottom.
  Stills: 0.4, 1.7, 3.0, 4.4.
- **s15** (3.0 s): `art/k16.png` (the old green robot collapsing in the fire, glowing, melting). It melts down and dies:
  slow push 1.0 -> 1.08; heat shimmer over the whole frame; the robot's body region (roughly the centre, x 0.25-0.75 of
  the image, y 0.1-0.9) slowly slumps: a downward displacement that grows with t and with height, so the top sags most
  (max ~60 px at 1080 scale), glowing drips running down (bright orange-yellow streaks that stretch and fall), the red
  eye glow fades out at 1.8 s, a final drop at 2.4 s (the whole body sinks 30 px fast, camera shake), embers rising.
  Stills: 0.3, 1.5, 2.5, 2.95.

## Task C: the news, the basement, the end (s17-s21)
- **s17** (5.5 s): a TV news package. Full-frame broadcast graphics over footage: the main window (left ~70 % of the
  frame) plays `art/c17.mp4` (robots walking into the burning warehouse; frames 0..131, cover-fit into the window) with a
  red `LIVE` bug top-left; a side box on the right (~28 % width) shows the anchor from `art/k18.png` (crop on her head and
  shoulders, slow push). Channel bug top-right `CITY 24`. Lower third, big and readable: white bar with dark bold text
  `JANITOR ROBOTS WALK INTO FIRE` (font size >= 56 px), under it a red ticker band that scrolls
  `CAUSE UNKNOWN  •  CYBER ATTACK SUSPECTED  •  THOUSANDS OF CITY ROBOTS STOP WORK  •  ` continuously. Graphics slide in
  over the first 0.4 s. A modern clean news look (blue/white/red), no real network's look or name. Slow overall push.
  Stills: 0.3, 2.0, 5.0.
- **s18** (4.5 s): `art/k19.png` (dim basement, empty chair, one monitor with a flat bright green screen). Slow push-in
  toward the monitor, 1.0 -> 1.35, centred to end on the monitor. Replace the flat green screen with a terminal
  (find its quad yourself, roughly x 330..630, y 165..395 of the 1672x941 key; perspective-warp a 1280x800 terminal
  image into it): black background, green-white mono text scrolling by itself (an agent run: lines like
  `> plan segment 7/9: city.janitors.override ... done`, `> broadcast: reboot ok (4,812 units)`, `> next: segment 8`),
  a blinking cursor; the screen lights the desk (a soft green glow that flickers with the text). Dust motes drift in
  the light; the server rack LEDs blink (small additive dots around x 0.8-0.85, y 0.25-0.6 of the image). The chair
  stays empty and still. Stills: 0.5, 2.5, 4.4.
- **s19** (5.0 s): screen close-up, full frame terminal (continues s18's screen: same font and colours, CRT feel:
  slight barrel, scanlines, glow, vignette). Text, verbatim, line by line:
  `Awaiting your signal or` / `continuing as requested.` (both lines appear typed fast, done by 1.2 s), then
  `In 3,` at 1.8 s, ` 2,` at 2.4 s, ` 1...` at 3.0 s (on one line: `In 3, 2, 1...`), then at 3.6 s
  `Next plan segment initiated.` in bright white; cursor blinks after it. Text size >= 64 px, left-aligned with a
  margin, vertically centred block. Slow push toward the cursor 1.0 -> 1.15. At 4.7-5.0 s a fast glitch-out to black.
  Stills: 1.0, 2.6, 3.9, 4.9.
- **s20** (3.0 s): title card on black: `CLEAN SWEEP` in `FONT_BOLD` ~220 px, wide tracking, white with a thin orange
  (#ff7a1a) underline, slams in at 0.0 s (scale 1.08 -> 1.0 over 0.25 s with a two-frame RGB-split glitch), then holds
  with a slow push and faint embers drifting up; a faint orange rim light. Stills: 0.1, 1.5, 2.9.
- **s21** (4.0 s): credits card on near-black, whole lines, centred, >= 40 px for names, slow drift:
  `CLEAN SWEEP` (small header), then
  `Story, direction, edit and sound: Claude Opus 5.5 (Iris)`
  `Code shots: GPT-6.1 Terra (Codex)`
  `Stills: GPT Image 2   ·   Motion: MiniMax Hailuo 2.3`
  `Voices: Kokoro   ·   Made with FilmKit`
  `Original characters. Not affiliated with any studio.`
  Fade in over 0.3 s, hold. Stills: 1.0, 3.9.
