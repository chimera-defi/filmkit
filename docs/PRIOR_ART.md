# Prior art: what we reuse, wrap or keep

Surveyed 2026-11-24 against the installed skills on our host and well-known open-source projects. The question for each
part was whether something else is a drop-in. Rule: add no dependency we do not need.

| part | existing options | verdict | why |
|---|---|---|---|
| scaffold a film from a brief | HyperFrames `init` ([hyperframes](https://github.com/heygen-com/hyperframes)) | keep ours | Ours scaffolds a plan, shots and audio from a brief, and it renders before any art exists. |
| keyframes: cost log, cache, spend cap | media-use skill (HeyGen, FLUX) | keep ours | It does not cover gpt-image through APIMart, the cheapest model that passed our bench. |
| video clips only where needed | HyperFrames avatar video, local LTX | keep ours | Those are not the veo/kling models our bench picked. |
| 2D compositor: parallax camera, plates, sprites, rigs, water | [Motion Canvas](https://github.com/motion-canvas/motion-canvas) (MIT), [Revideo](https://github.com/redotvideo/revideo) (MIT), [Remotion](https://github.com/remotion-dev/remotion) (source-available, paid company licence), HyperFrames (HTML/DOM timeline) | keep ours | None ships our depth camera, rigs, water or particles. Ours is about 500 lines of core and renders cut 12 bit-exact. Remotion's licence is wrong for an MIT kit. |
| parallel chunked render with a frame-count check | Remotion Lambda, HyperFrames render | keep ours | `render.sh` is 18 lines, already done. |
| chroma key, sprite cells | [rembg](https://github.com/danielgatis/rembg) (MIT) | keep ours; rembg optional | Flat-magenta keying works with Pillow alone. rembg pulls in onnxruntime and a model download. |
| sound beds, cue effects | media-use (music/sfx assets) | keep ours | Ours is stdlib and locked to timeline cues; media-use only supplies files. |
| grade and mux | [ffmpeg-python](https://github.com/kkroening/ffmpeg-python), [editly](https://github.com/mifi/editly) | keep ours | It is one ffmpeg filter graph in `finish.sh`. |
| review: strips, pop scan, blind ranking | [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) (BSD-3), HyperFrames `measure cuts` | keep ours; PySceneDetect optional | Our cuts come from the timeline, so detection is not needed. |
| 2D math animation | [Manim](https://github.com/ManimCommunity/manim) (MIT), [Lottie](https://github.com/airbnb/lottie-web) (MIT) | not used | Built for vector explainers and UI motion, not painted plates. |

Overlapping local skills: `hyperframes*` is a parallel HTML-to-video stack, best for titles, captions and kinetic type
over a film (its registry has about 450 blocks). `media-use` supplies music, SFX and voice assets. `reverse-any-video` and
`style-sampling` rebuild a given video or template. They are companions to this kit, not replacements.
Licences marked here are from each project's repository; check one again before adopting it.

## Inspiration for the code-painting path (ideas only; no code or text copied)

| source | licence | what we took | where it lives |
|---|---|---|---|
| fofr.ai, "Painting 1990s anime scenes in Python" (2026-11-20) | article, no code licence stated | paint each plane flat, warp it through one metric camera, one sun vector, depth bands, tapered ink, gouache dabs, 35mm finish, the 1:1 crop audit | `filmkit/paint/*` (our own implementation), [PAINT.md](PAINT.md) |
| [The Last Page](https://github.com/ChetasLua/the-last-page) (ChetasLua, 2026-11-24, commit c41fef3) | **no LICENSE file: all rights reserved** | read for ideas only: form-following stroke repaint with label-clipped edges, per-beat time ranges and a colour script in the brief, a "must not look like" list, a per-frame CPU budget | `filmkit/paint/strokes.py`, `parse_brief`; [LEARNINGS_LAST_PAGE.md](LEARNINGS_LAST_PAGE.md) |
| Hertzmann, "Painterly Rendering with Curved Brush Strokes of Multiple Sizes" (SIGGRAPH 1998) | published paper | coarse-to-fine curved strokes placed where the canvas differs from the guide | `filmkit/paint/strokes.py` |
| Vox-style map explainer prompt (a public post, author unnamed) | none stated | the brief behind the vox-map style pack | `filmkit/styles/vox_map`; the post itself is copied verbatim in `docs/styles/vox-map/PROMPT.md` (see [PUBLIC_READINESS.md](PUBLIC_READINESS.md)) |
| [sand3d](https://github.com/Sandflow-ai/sand3d) | Apache-2.0 | optional 3D props, imported at run time only, never bundled | `filmkit/model3d.py`, [SAND3D_ASSESSMENT.md](SAND3D_ASSESSMENT.md) |

The Last Page and the fofr.ai article are the same technique family, so one implementation (`filmkit.paint`) serves both.
Neither project's code, text or frames are in this repo. `strokes.py` was written by an agent that was given only a
technique-level spec and the Hertzmann paper, not The Last Page's source. A check of the new
code against The Last Page's engine files found only generic shared names (numpy calls, English words) and small round
decimals (.1 to .8), none of its distinctive constants or function shapes.

## Film-making practice from claude-make-an-anime (read 2026-11-25; ideas only, no code or text copied)

| source | licence | what we took | where it lives |
|---|---|---|---|
| [claude-make-an-anime](https://github.com/makevoid/claude-make-an-anime) (makevoid) | MIT | stale-art key, pre-spend table, loudness, plugin manifests, plan lint; the rest is prose below | [ANIME_PLUGIN_ASSESSMENT.md](ANIME_PLUGIN_ASSESSMENT.md) |

Planning and review templates only; there is no parser.

### Camera brief (one block per shot)

Fields: `move`, `from`, `to`, `timing` (hold / move / settle, in s), `anchors`, `focus`.

| move | timeline camera keyframes |
|---|---|
| locked | one keyframe, no change |
| push | zoom in on the subject |
| pull | zoom out |
| pan | x travels, same depth |
| tilt | y travels |
| truck with parallax | x travels, layers shift by depth |
| crane | y and zoom together |
| orbit | partial arc of x with a small zoom |
| rack focus | focus depth changes, position holds |
| handheld | small noise on x, y |
| whip | fast pan with a blur, cut on the end |

### Camera rules of thumb

- One primary move per shot; alternate moving and static shots.
- Match the direction of consecutive moves, or cut on a hold.
- No camera move during a spoken line unless very slow.
- Keep arcs partial; a full spin reads as a stunt.
- The last shot before a smash cut holds still.
- One runner per shot: the camera travels with that runner, the near foreground passes faster than the background, and cuts go between runners.

### Held drawings are legitimate

Anime holds a drawing for 2-3 frames. Inspect the first 12 consecutive frames before calling an opening pop a defect.
Mark an intentional freeze as intended (`continuity --allow`), not as an error.

### Effects and clip subjects

- Effects must not sit on top of the painting. Draw them before the grade, in the scene's light, with a contact shadow (`fx.js`).
- Sell a hit with the cut, a short jolt, a brief flash and sound, not glow rings or auras.
- Keyed or video-model clip subjects stay put, or are painted into their plate with shared light and a contact shadow.
- Action stays in code, with feet driven by distance.

### Review record

Default rows: contact shadow on the ground; light match of overlays; action and pace (seconds until the action begins);
continuity from the last frame to the next first frame; the frames right after a flash; scale against a known object.
Mark a check "unverified" when only stills were inspected; watch at normal speed with sound before accepting. This can be
filled into `review_tmpl.txt` `{CHECKLIST}` later.

### Process

- Pilot 2 representative assets, the hook and the emotional peak, reviewed before fan-out (`--shot` makes it one command).
- Builders own only `shots/<their id>.js` and `art/<their id>*`; `plan.json`, the character sheet and the palette belong to the orchestrator.
- Accept a shot only with a named review file.

### Provider lessons

- Choose the cheap resolution tier explicitly, never the provider default; keep generation resolution separate from assembly resolution.
- Record per-model allowed durations and sizes by hand; test dimensions with a few-pixel tolerance (a 480p tier returned 856x478).
- Never retry a POST; a COMPLETED status carrying an error is a failure.

### Audio ideas deferred until a voice source exists

- Voice line timings set shot lengths; a line ends at least 0.5 s before a cut.
- Duck the bed or music 6-8 dB under voice spans, padded by 0.15 s with 0.2 s ramps.
- A supplied music wav is trimmed and faded to film length; check the RMS-per-second track for near-silent stretches.
