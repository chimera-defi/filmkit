# tools_v2: "Sticker bomb" tools demo (2026-12-05)

47.4 s, 1920x1080 and a 1080x1920 phone cut, 30 fps, code-made sound. One wall of brushed steel gets a sticker slapped on it every
0.2 to 0.8 s: the 16 tools of `../../FILMKIT_16_TOOLS.md`, 12 new FilmKit pieces (media still, clip and music, FlowDrop, cheap-first,
the budget gate, the call cache, paper theatre, GLSL studies, the review loop, Ingredients, any provider) and the 29 looks of the
`shrek_mug` film. Stickers lap over each other in five finishes: glossy, anime cel, holographic, flat die-cut, linocut.
The camera snaps to each slap, the last act pulls back to the whole wall. v1 (`../tools16`) gave a tool 2.5 s; v2 gives it 0.6 s.

## Make it
```bash
KEYED=/abs/path/to/keyed/mug/pngs ./build.sh both   # KEYED only on the first run (the 29 die-cut mugs are kept in assets/mugs)
```
`make.py` writes `v169/` and `v916/` (timeline, manifest, seeded layout; git-ignored) from `items.json`; `render.sh` of the kit draws
`shots/wall.js` in parallel chunks; `audio/make.py` writes the sound from the slap times in `schedule.json`; FFmpeg adds grain,
two-pass loudnorm (-16 LUFS) and the mux. Every frame is a pure function of time (no `Math.random`).

## Files
- `items.json`: the 66 stickers (stage, label, glyph, finish, colour, art). `make.py`: die-cut, slap times (150 bpm grid), snake layout.
- `lib/glyphs.js` (29 line icons, Claude Sonnet 5.5 builder), `lib/stickers.js` (five finishes, landing, glints), `shots/wall.js` (camera, steel, caption, credits).
- `audio/make.py`: smack per slap, 150 bpm bed, riser and crash on the pull-back. `STORY.md`, `IDEAS.md`: the beats and the ask.
- `assets/mugs/`: the 29 mug images from `../shrek_mug` (GPT Image 2), die-cut with a bone border. `glyph_sheet.jpg`: the 29 icons.

Credits: Film, code and direction: Claude Sonnet 5.5. Mug art: GPT Image 2.
