# vox-map extras (opt-in)

`FK.vox({ extras: true })` turns these on. A bare `FK.vox()` draws exactly the pack as before. Pixel values are for a 1920 wide frame
(sizes, offsets, text); they scale by `min(W/1920, H/1080)`, widths and x positions by `W/1920`, and are exact at 1920x1080.
Defaults live in `tokens.json` under `extras`, story fields override them. When both `label` and `credit` are set and would overlap, the credit sits just below the label.

![The scaffold film with captions, label, credit and end card at 1920x1080 (top), 1280x720 (middle) and 390 wide (bottom)](../../img/vox_extras_sheet.jpg)

| Story field | What it does | Default |
|---|---|---|
| `flip: true` on a piece or mover element | mirror it about its anchor | off |
| `captions: true` (or `{size, bottom, sheet_up}`) | narration typed word by word along the bottom (reads `timing.json`); for a beat that has a sheet it moves to `sheet_up` px above the bottom edge (the pack's sheet is a fixed 1060x250 px, so this one is not scaled) | 52 px, 70 px up, 344 |
| `credit: "text"`, `credit_at: [x, y]`, `credit_bg` (palette name or colour) | typed strip after the last beat | [470, 72], yellow |
| `label: "text"`, `label_size` | standing strip, top right | 40 |
| `endcard: {lines, frames}` | card over the last `frames` frames; first line bold | none |
| `cross_scale` | size of the ink X (a transform, stroke unchanged); the old films used 2.4 | 1 |
| arrow `dashed: "nohead"` | plain line, no arrowhead | none |
| element `{"type": "label", text, lon, lat, size, at}` | a map label that fades in at its cue and stays | none |

Build fields (all optional; absent, the build is unchanged):
- `pace`: seconds per syllable, or `{syl, comma, stop, beat}` (defaults .27 / .2 / .5 / .9 s). It switches the no-voice timing model on; `hold`, `tail` and `lang` are read only when the story has `pace`.
- `hold: {beat: s}` replaces the beat gap for that beat. `tail`: seconds after the last word (default 1.3). `lang: "es"`: Spanish syllable count, .215 s per syllable.
- A story without `pace` builds exactly as before, whatever else it carries. With `--voice` they apply only if the voice cannot be timed and the build falls back to the model. A film that patches `build.model_timing` keeps its own model.
- Cues take `"word#2+6"` (second occurrence, six frames later) as well as `"word+6"` and `"word#2"`.
- `python -m filmkit.styles.vox_map.translate story.json tr.json OUT.json` makes the same film in another language from three tables
  (`script`, `text`, `cue`); see the module docstring. A table miss raises `KeyError`.

## Film extensions
A film adds its own things in its `shots/vox.js`, before `FK.vox({ extras: true })`. The kit holds no film effects, only these hooks.

- `FK.vox_.pieces[kind] = [w, h, ax, ay, draw(g)]`: a piece kind cut with the pack's halftone, scissor edge and shadow (no grain, no splash). It works as a `piece` element and as an `arrow`/`trail` mover. It has one look: `sad` and `swap_sad` are ignored (use `cue_fields` and `pieceFx` for a swap).
- `FK.vox_.elements[type] = (g, e, f, c) => {}`: draws elements of that type (extras on), in the pack's paper layer and order. `f` is the frame, `c.s(lon, lat)` projects, `c.z` is the zoom.
- `FK.vox_.pieceFx = (g, e, f, draw, p) => {}`: wraps every piece and mover (extras on). `draw()` draws it as normal; `draw({kind, sad, x, y, k, s})` overrides those values; `p` holds the values the pack would use.
- Story `"cue_fields": ["sink", "swap", "steps"]`: those element fields are resolved to frames with the same resolver as `at`. A value can be a cue (`"word#2+6"`), a list whose first item is a cue (`["cue", "kind"]`), or a list of such lists (`[["cue", 3], ["cue2", 4]]`). Naming `at`, `end` or `swap_sad` is an error. `translate` handles these fields too.

Worked example: a piece that sinks after a cue, and a "ripple" element. The piece needs an explicit `end`: without one it ends with the beat it starts in, and a sink cued in a later beat would never be seen.
```js
// story.json: {"cue_fields": ["sink"], "elements": [{"type": "piece", "kind": "boat", "lon": 10, "lat": 5, "at": "beat:1", "end": "beat:4", "sink": "gone"},
//                                                    {"type": "ripple", "lon": 10, "lat": 5, "at": "gone", "end": "beat:3"}]}
FK.vox_.pieces.boat = [200, 120, 100, 100, g => { g.fillStyle = 'rgb(90,90,90)'; g.fillRect(0, 40, 200, 60); }];
FK.vox_.pieceFx = (g, e, f, draw, p) => {
  if (e.sink == null || f < e.sink) return draw();
  const u = Math.min(1, (f - e.sink) / 30); g.save(); g.beginPath(); g.rect(0, 0, 1e5, p.y); g.clip();   // everything below the waterline is hidden
  draw({ y: p.y + u * 90 }); g.restore();
};
FK.vox_.elements.ripple = (g, e, f, c) => {
  const [x, y] = c.s(e.lon, e.lat), u = (f - e.at) / 40; g.save(); g.strokeStyle = '#1D1C20'; g.globalAlpha = Math.max(0, 1 - u);
  g.beginPath(); g.ellipse(x, y, 40 + u * 120 * c.z, 14 + u * 40 * c.z, 0, 0, 7); g.stroke(); g.restore();
};
FK.vox({ extras: true });
```
