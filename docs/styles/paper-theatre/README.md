# paper-theatre: a cut-paper set at night in the rain, drawn in code

![four frames: a hand sets a paper boat on the gutter; a child under a yellow umbrella; a bike wheel's splash strikes the umbrella; the boat sails into a gold canal](../../img/paper_theatre.jpg)

A street built like a toy theatre: flat paper sheets in cool slate blues, cut edges, soft drop shadows between depth
layers, warm amber windows, rain, and one yellow accent. The finale switches to warm gold. Every pixel is drawn by
code on the kit's canvas compositor, with no generated art and $0 spent.

- **Built by:** Gemini 4 Neon (High), in 5 build calls (about 67 min of agent time), under a Claude Opus 5.5 director.
  The model was not shown an example image; it was given the look name and a storyboard.
- **First use:** a 36 s, 4:5 (1080x1350), 24 fps short film. Mix at -16.2 LUFS integrated, true peak -1.8 dBFS.
- **Code:** [`filmkit/styles/paper_theatre/paper.js`](../../../filmkit/styles/paper_theatre/paper.js) (`window.PAPER`).
- **Look preset:** `look: paper-theatre` in a brief (the generated-art route; prompts and grade in `filmkit/styles/looks.json`).
  The preset says "at night"; also put the time of day in the first beat, and name any light change in its beat, so the
  continuity checks tag the shots right.

## Use it
Copy `paper.js` into the film as `lib/paper.js`, then list it in `manifest.json`: `"libs": ["lib/paper.js"]` (it needs
only the kit core, no helpers). Shots call `const P = window.PAPER;`. It is deterministic: it uses no
`Math.random`, no clock and no state carried between frames, so chunked renders match.

| part | functions | reuse |
|---|---|---|
| paper primitive | `sheet` (jittered cut edge, drop shadow, fibre texture), `jitter`, `tornStrip`, `rectPoly`, `arcPoly`, `polyPath` | any film |
| set | `sky`, `rooftops`, `houses`, `kerbAndGutter`, `canalWater`, `blurredStreetBg` | any town or water scene |
| weather | `rain`, `rainRings`, `kerbDrips`, `canopyPatter`, `splash` | any rain scene |
| props | `boat`, `foldPaper` (sheet → half → triangle → boat), `umbrella`, `boots`, `hand`, `bike` (rigid, spokes), `gull`, `counter` | adapt or replace per film |
| finish | `grade` (cool multiply or warm soft-light, then vignette), `PAL` (palette), `mixHex` | any film |

## What makes the look
1. **Four depth layers**, each with its own drop shadow: far roofs, houses, kerb, and the near street or water. Parallax
   comes from the layers moving at different rates. `sheet`'s default shadow sits at 6/9 px offset with a 14 px
   blur, scaled with the frame; a layer can override it.
2. **Paper, not vector.** The large shapes are `sheet`s: by default the edge is jittered 1.6 px every 20 px, and a 256 px
   fibre texture sits on top at 0.28 alpha (small details such as spokes are drawn directly). Remove either and it reads as flat vector art.
3. **A cool field with one warm accent.** Slate blues (`#2f4257` to `#698096`) carry the frame. Lit windows are muted amber
   (`#c8a464`), and one saturated yellow (`#f4c424`) belongs to the hero. The gold finale changes the palette at a cut, never
   inside a shot.
4. **Rigid things stay rigid.** The bike is drawn as a solid object with rotating spokes and is never warped.
5. **Sound measured, not guessed.** The builder wrote its own levels script: music ducks 7.2 dB under each splash, and
   splashes land 11-14 dB over the ducked music.

## Push harder next time
The first film is good, not finished. Ask for these up front:
1. **Depth in the finale.** The gold canal is flat horizontal bands. Give it the same four layers as the street: far
   bank, mid boats or bridges, near water with reflections, foreground reeds or a railing.
2. **A clear line of sight at the peak.** The first build put the cause (a bike-wheel splash) and the effect (the umbrella
   shield) in one frame, but the wheel hid the hit. A review caught it. Brief the peak as "what must be visible,
   unobstructed, at 390 px wide", then check it at that size.
3. **Water under every floating thing.** A boat rode on stone for a few frames before reaching the water. Draw water
   wherever a float path goes. **Kit check done.** Sample the contact point and water bands on every frame.
4. **No leftover shards.** Splash pieces left ghost fragments on the road until they were clipped to the gutter band. Clip
   every particle system to the surface it belongs to. **Kit check done.** Review the visible particle bounds after clipping.
5. **In-between poses.** The child turns from front to side in one frame. Add one or two three-quarter poses.
6. **Every cue gets a sound.** The wheel cues had no sound of their own, and two late beats landed 4-5 frames after their cue.
   **Kit check done.** Use `filmkit.review.cues --require-all` to score every timeline cue.
7. **More paper physics.** Wet paper could darken and sag, the boat could take on water, and rain could spot the sheets.

## Run the checks

Export one sample per active frame in final canvas coordinates, after camera and layer transforms.
Use the frame's drawn geometry for the band edges. Each input file is a JSON array.
Bands are rectangles in `[left, top, right, bottom]` order, with inclusive edges.

| Command | Example frame | What it flags |
|---|---|---|
| `python3 -m filmkit.review.surfaces float-path path.json` | `{"frame":8,"point":[4,6],"water":[[0,5,10,9]]}` | The float's contact point misses every water band. An empty water list flags the frame. |
| `python3 -m filmkit.review.surfaces particle-clip particles.json` | `{"frame":8,"surface":[0,5,10,9],"particles":[[4,6],[8,7,11,8]]}` | A point or any part of a particle rectangle extends outside its system's band. Here particle index 1 crosses the right edge. |

Both commands print a JSON list of violations and exit 1 if it contains any entries.
Python callers can pass the same records to `check_float_path` or `check_particle_clip` in `filmkit.review.surfaces`.

Run `python3 -m filmkit.review.cues effects.wav --timeline timeline.json --fps 24 --tol 3 --require-all`
on the effects stem, using the film's frame rate. Timeline cue times are in seconds, e.g. `{"cues":{"impact":0.5}}`.
The command exits 1 if any cue lacks a detected attack within three frames on either side, including cues listed in `--swell`.
