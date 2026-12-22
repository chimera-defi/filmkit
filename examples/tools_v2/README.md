# tools_v2: "Sticker bomb" tools demo (2026-12-05)

43.9 s, 1920x1080 and a 1080x1920 phone cut, 30 fps, code-made sound. One wall of brushed steel gets a sticker slapped on it every
0.09 to 1.1 s: the 16 outside tools and every section change breathe so they can be read (agents about 1 s each), the speed-up is inside a section, and the mug looks are a burst. The stickers: the 16 tools of the tools16 film (`../tools16/README.md`), 14 new FilmKit pieces (media still, clip and music, FlowDrop, cheap-first,
the budget gate, the call cache, paper theatre, GLSL studies, the review loop, Ingredients, any provider, the map style, code music),
the 7 agent skills, 3 agents (Iris, Wren, Rook), 12 film styles (a frame of each earlier film's look with its name, no mugs) and the 29 looks of the `shrek_mug` film.
Stickers are grouped by kind (tools, new, skills, agents, styles, looks), each group a block on the wall with a small gap, the styles block set slightly off the grid. They lap over each other in five finishes: glossy, anime cel, holographic, flat die-cut, linocut.
The film opens on the FILMKIT title sticker, whole and bright; the mug appears only in the looks burst.
The camera snaps to each slap, the last act pulls back to the whole wall. v1 (`../tools16`) gave a tool 2.5 s; v2 gives an outside tool 0.45 to 0.65 s, our own stickers 0.3 to 0.5 s, agents about 1 s and the mug looks 0.09 to 0.18 s.

## Make it
```bash
KEYED=/abs/path/to/keyed/mug/pngs ./build.sh both   # KEYED only on the first run (the 29 die-cut mugs are kept in assets/mugs)
```
`make.py` writes `v169/` and `v916/` (timeline, manifest, seeded layout; git-ignored) from `items.json`; `render.sh` of the kit draws
`shots/wall.js` in parallel chunks; `audio/make.py` writes the sound from the slap times in `schedule.json`; FFmpeg adds grain,
two-pass loudnorm (-16 LUFS) and the mux. Every frame is a pure function of time (no `Math.random`).

## Files
- `items.json`: the 92 stickers (stage, label, glyph or art or swatch, finish, colour). `make.py`: die-cut, slap times (150 bpm grid), one block per group.
- `lib/glyphs.js` (38 line icons, Claude Sonnet 5.5 builder), `lib/stickers.js` (five finishes, landing, glints), `shots/wall.js` (camera, steel, caption).
- `audio/make.py`: smack per slap, 150 bpm bed, riser and crash on the pull-back. `STORY.md`, `IDEAS.md`: the beats and the ask.
- `assets/mugs/`: the 29 mug images from `../shrek_mug` (GPT Image 2), die-cut with a bone border. `glyph_sheet.jpg`: the 29 icons.
- `frames.py` cuts the 12 style swatches to `assets/styles/*.jpg` (660x495) from frames of our earlier films (`PW=... python3 frames.py`; needs those films' mp4s locally).

## Credits
The last 5 s are the standard FilmKit end card (`filmkit/helpers/endcard.js`, switched on by `"endcard"` in `timeline.json`, written by
`make.py`): the models credited, then the repo link and Chimeric Labs. Every new film gets one from `filmkit new`; `"endcard": false` opts out.

Directed by Iris: Claude Sonnet 5.5. Mug art: GPT Image 2. Style frames: our earlier films (GPT-6.2 Astra, Kling, Seedance, MiniMax Hailuo); shaders and clay lantern by gokayfem, dot lattice by 0xSero (MIT).
