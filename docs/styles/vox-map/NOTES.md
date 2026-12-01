# vox-map: notes on the source brief

`SOURCE.md` here summarises, in our words, the public post (author unnamed) that the pack started from. This file
says what we took, what we think is underspecified or wrong in it, and what the kit does instead.

Every story field, the zoom scale, elements and cues: [STORY.md](STORY.md).

## What is smart in it
- **One map, one shot.** The whole film is a camera over a single engraved map, so continuity is free: there are
  no cuts to match. The kit models it as one timeline shot (`vox`) and keeps render splitting and review as they are.
- **The ink is drawn in screen space.** Control points are projected each frame, so the marker stays 5-6 px at every
  zoom. Zooming a pre-drawn ink layer would fatten it.
- **Mip levels chosen by zoom.** A 7200 px engraving drawn small would shimmer, and picking a pre-halved level stops that.
- **Boil plus on-twos.** Paper jitter every 8 frames, with steps on twos, gives a "never a still frame" rule at almost no cost.
- **Cues are words.** "word#n ± frames" ties every element to the narration, and repeated words get an occurrence number.
- **The gotcha paragraph is real experience:**
  - Closing corners of a polygon get rounded into fake coasts.
  - Every element needs an end, or tags collide.
  - A note that fits wide can sit off-screen when zoomed.
  - The crayon must merge with max(), not overwrite.
  - The title card is sized from its line count.

## Underspecified or wrong
- **"No other colours, ever" vs the paper multiply.** A paper texture multiplied over every frame (clouds, fibres,
  creases, vignette) moves every pixel off the four palette values by design. The yellow multiplied over the hatching
  also comes out darker than #EDBD2E. Our reading: the ban covers *authored* colours. `paper.py` keeps mean brightness
  near 0.93 so the board stays close to #EFEBE3, and a checker should test hues, not exact values.
- **"Draw the map at least 25° beyond any shot" vs "the camera never shows past the map's edge".**
  - The two rules overlap: once the camera clamps to the map, no margin is needed to hide the edge. A margin only
    stops the clamp from pulling a shot off its target.
  - A fixed 25° is also the wrong unit. At world zoom a shot can span more than 100°, and at city zoom 25° is thousands of pixels.
  - We clamp, and the margin is left to the story's `bounds`.
- **"7200 px wide" plus zoom above 1.** The mips only cover zoom < 1. Zoomed in, the pre-rendered map is magnified,
  and the 8-48 px sea rings and 22 px hatching fatten into blobs (seen in our first Elcano sheet at zoom 1.5). The
  brief gives no rule for this. In practice, keep zoom ≤ ~0.9 or widen the map (the Elcano film uses 14000 px for 407°).
- **Hand-written coast vertices.** These work for one sea, but not for a voyage round the world.
- **The antimeridian is not covered.** A westward circumnavigation leaves the map on the left edge.
- **"One move every 1-3 sentences, 16-26 frames long."** For an ocean-crossing pan, 26 frames is a whip. The Elcano
  film uses 30-50 frame moves on its long legs.
- **"faster-whisper, else silencedetect".** Neither covers having no voice at all, which is what a draft without a
  recording needs.
- **"(INTER_AREA)".** This assumes OpenCV. It is not available on every host, and the browser's high-quality downscale does the same job.

## What the kit changed
- The pack is built on the kit's canvas engine (Playwright + ffmpeg), not numpy/OpenCV. We reuse:
  - `timeline.json` and `render.sh` parallel chunks with frame-count checks;
  - the `render.js --sheet` contact sheet;
  - `filmkit.cut.audio` mixing.
- **Shared code lifted into core:**
  - five synth kinds in `filmkit/cut/audio.py` (slap, scratch, tick, scribble, whoosh), usable by any film;
  - the engine helper loader takes a path (`styles/<pack>/<file>`) plus `FK.wait` (promises awaited before the first frame, used for fonts).
- **Timing:**
  - faster-whisper is behind an import guard, then ffmpeg silencedetect with syllable spread;
  - with no voice, a word-duration model (syllables × 0.2 s, plus pauses) runs; `timing.json` records which one ran;
  - every element without an `end` ends at the next beat.
- **Coasts:**
  - `map.natural_earth: true` loads Natural Earth 1:110m land (public domain), copied every 360° so a voyage can keep going west;
  - `map.featured: ["Spain"]` adds a country outline as a yellow region (outline only, no coast stroke);
  - hand polygons still work and can be mixed in (the Elcano film adds Santiago, Cape Verde, which is too small for 1:110m);
  - coastlines are approximate, and films should say so.
- **Fonts:** the four families are vendored from google/fonts with their licences. Libre Caslon is a variable font, so Regular and Bold share one file.
- **Cost caps:** not used, since the pack makes no paid calls.

## Spec gaps kept as they are
- Typewriter ticks: one tick per typed letter was asked for, but sound events closer than 3 frames merge, so a
  one-letter-per-frame title ticks every third frame.
- X marks: the brief said "two 20 px strokes"; ours span 40 px (20 px half-length), which reads at 1080p.
- A cue in plain seconds is not offset by the voice start frame.
- The ±180° seam: no fake coast is drawn, but a small V gap shows where the smoothed coast ends pull back from the cut.
