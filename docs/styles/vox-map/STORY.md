# vox-map story.json reference

Everything in `story.json`, read from the build (`build.py`) and the drawing code (`vox.js`, `map.js`, `ink.js`, `collage.js`, `tokens.json`).
Opt-in extras (captions, label, credit, endcard, flip, film hooks) are also in [EXTRAS.md](EXTRAS.md).

**`filmkit new --style vox-map` writes a sample story (a sea voyage).** Replace its `title`, map `bounds`, `land`, `labels`, `camera` and every element, or they stay in your film.

## Commands
```
PYTHONPATH=<kit> python3 -m filmkit.styles.vox_map.build FILM [--voice voice.wav]   # story_resolved.json, timeline.json, out/track.wav
FILMKIT_HOME=<kit> bash FILM/render.sh [OUT.mp4] [JOBS=3]                         # frames -> FILM/out/film.mp4 (an OUT is relative to where you run it)
PYTHONPATH=<kit> python3 -m filmkit.cut.music FILM [--mux]                         # out/music.wav, out/mix.wav, out/final.mp4
```

## Top-level fields
| Field | Meaning | Default |
|---|---|---|
| `title`, `fig` | film name; the title card's `FIG. 0n` tag | `fig` 1 |
| `size`, `fps` | `"1920x1080"`, frames per second | 30 |
| `script` | list of sentences; each is a beat | required |
| `map`, `camera`, `elements` | see below | required |
| `captions` | `true` or `{size, bottom, sheet_up}`: narration typed on screen (extras) | off (the template sets `true`) |
| `label`, `label_size`, `credit`, `credit_at`, `credit_bg`, `endcard`, `cross_scale` | extras, see EXTRAS.md | off |
| `music` | `{"bpm": 96, "sections": [[beat, "calm"\|"tense"\|"tune"], ...]}` for `filmkit.cut.music` | one calm section |
| `pace`, `hold`, `tail`, `lang` | timing without a voice: s/syllable (or `{syl, comma, stop, beat}`), `{beat: s}` holds, seconds after the last word, `"es"` | model .2 s/syllable |
| `match` | path to another film's `timing.json`; beats are refitted onto it | none |
| `cue_fields` | extra element fields holding cues (never `at`, `end`, `swap_sad`) | none |

## Map
| Field | Meaning |
|---|---|
| `bounds` | `[lon0, lat0, lon1, lat1]`; the camera never shows past it |
| `width` | pre-drawn map width in px (default 7200); height follows from the bounds |
| `land` | list of `{name, pts: [[lon, lat], ...], featured}`; `featured: true` is cross-hatched and `reveal`able |
| `natural_earth` | `true`: real 1:110m coasts (approximate), repeated every 360 degrees. Adds to `land`, so drop the sample's hand-drawn `land` when you use it |
| `featured` | country names (Natural Earth) drawn as a yellow outline region; a miss lists close names |
| `borders` | list of polylines `[[lon, lat], ...]`, dashed |
| `compass` | `[lon, lat]` of one compass rose |
| `labels` | `{text, lon, lat, size (36), italic, rot (degrees)}`, letter-spaced serif |

## Zoom scale
The map is `width` px wide for `lon1 - lon0` degrees, so at zoom 1 one degree of longitude is `width / (lon1 - lon0)` px, drawn 1:1
(1 map px = 1 screen px). Latitude degrees are taller by 1/cos(mid latitude), so shapes keep their proportions.
At zoom `z` a degree is `z * width / (lon1 - lon0)` px, so a 1920 px frame shows `1920 * (lon1 - lon0) / (width * z)` degrees of longitude (a 1080 px frame shows `1080 * (lon1 - lon0) * cos(mid lat) / (width * z)` degrees of latitude).
Example: bounds `[-85, -55, 15, 62]`, width 7200: 72 px per degree, zoom 1 shows 26.7 degrees, zoom 0.5 shows 53 degrees.
A small region: bounds `[8, 33, 30, 42]` (22 degrees), width 7200: zoom 0.3 shows 19.6 degrees (both ends of the sea), zoom 0.9 shows 6.5 degrees (one island).
Rule of thumb: pick `z = 1920 * (lon1 - lon0) / (width * degrees_wanted)`. Zoom above 1 magnifies the pre-drawn map (hatching and sea rings fatten),
so raise `width` instead of zooming in. Labels and polygons are drawn into the map, so label `size` is in map px and shrinks with zoom (a 40 px label at zoom 0.5 is 20 px).
Ink, tags, notes, pieces and ransom text are screen px at every zoom; only their anchors follow the map.

## Camera
`[{at, lon, lat, zoom, dur}, ...]`, in order. Each key moves from the previous key's pose to this one over `dur` frames starting at `at`
(`at` is a cue; `dur` frames; the first key just sets the start pose). Position eases with smoothstep, zoom in log space. Moves of 20 frames or more
and under 1.8x in zoom stay silent; a faster or bigger move adds a whoosh. 16-26 frames suits a short cut-in; use 30-50 for a long pan.

## Elements
Every element has `at` (cue) and optional `end` (cue); without `end` it ends at the next beat after `at`. `lon`, `lat` anchor it on the map;
`dx`, `dy` offset in screen px. Elements more than 500 px off screen are skipped (except ink).

| `type` | Fields (default) | Look |
|---|---|---|
| `reveal` | `region` (a `featured` land name) | yellow sweep south to north, stays painted |
| `title` | `lines`, `date` | beige card top left (560 px wide), typed; adds `FIG. 0n`. Keep tags and labels out of that corner while it shows |
| `tag` | `text`, `size` (24) | yellow letter-spaced strip |
| `piece` | `kind`, `scale` (1), `sad`, `swap_sad` (cue: turns sad then), `flip` (extras only) | cut-paper figure |
| `ransom` | `text`, `size` (96) | cut-out letters, one every 3-4 frames |
| `arrow` | `pts` (lon/lat list), `mover` (a piece kind), `dashed` (`true`, or `"nohead"` for no head, extras only), `scale` (.8) | inked arrow; the mover rides it |
| `trail` | `pts`, `mover`, `scale` (.8) | dashed arrow, same as `arrow` with `dashed` |
| `note` | `text`, `size` (64) | marker handwriting |
| `x` | `tag` (strip below it) | inked cross |
| `circle` | `r` (60 px) | hand-drawn ring |
| `sheet` | `line`, `word` | beige sheet bottom centre, bold line plus a ransom word |
| `highlight` | `target: "sheet"` | yellow band under the sheet's word; needs a live `sheet` |
| `label` | `text`, `size` (36) | map label that fades in and stays (extras on) |

Piece kinds (also `mover`): `king`, `sailor`, `merchant`, `ship`, `document`, `coins`, `sack`. Others: add one in a film's `shots/vox.js` (EXTRAS.md).

## Cues
| Cue | Frame |
|---|---|
| `"word"`, `"word#2"` | start of that word (first or nth occurrence, punctuation ignored) |
| `"beat:3"` | start of beat 3 (beats are 0..N-1) |
| `"beat:end"`, `"beat:end-30"` | one past the last frame: an `end` that runs to the close; start something on the last frame with `"beat:end-1"` |
| `2.5` (a number) | seconds; not offset by the voice start |
| a word or beat cue `+N` / `-N` | shift by N frames (not for numbers) |

`"beat:5"` on a 5-beat script is an error; use `"beat:end"`. Beats open 6 frames before their first word. Word cues carry the 4-frame voice start; number cues do not.

Your own element types: `FK.vox_.elements[type] = (g, e, f, c) => {}` (extras on; see [EXTRAS.md](EXTRAS.md)).
