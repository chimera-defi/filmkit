# Prior art: what we reuse, wrap or keep

**Nothing else does brief to painted layers to capped generation to review for this look, so the kit keeps its own
small pieces and borrows ideas, never code, from the sources credited at the end. One exception: films may opt in to
running MIT shader studies from glsl-studies, fetched at a pinned commit (last section).**

Surveyed 2026-11-24 against common agent skills for video and well-known open-source projects. The question for each
part was whether something else is a drop-in. Rule: add no dependency we do not need.

| part | existing options | verdict | why |
|---|---|---|---|
| scaffold a film from a brief | HyperFrames `init` ([hyperframes](https://github.com/heygen-com/hyperframes)) | keep ours | Ours scaffolds a plan, shots and audio from a brief, and it renders before any art exists. |
| keyframes: cost log, cache, spend cap | media-use skill (HeyGen, FLUX) | keep ours | It does not cover gpt-image through APIMart, the cheapest model that passed our bench. |
| video clips only where needed | HyperFrames avatar video, local LTX | keep ours | Those are not the veo/kling models our bench picked. |
| 2D compositor: parallax camera, plates, sprites, rigs, water | [Motion Canvas](https://github.com/motion-canvas/motion-canvas) (MIT), [Revideo](https://github.com/redotvideo/revideo) (MIT), [Remotion](https://github.com/remotion-dev/remotion) (source-available, paid company licence), HyperFrames (HTML/DOM timeline) | keep ours | None ships our depth camera, rigs, water or particles. Ours is about 500 lines of core and renders the reference film bit-exact. Remotion's licence is wrong for an MIT kit. |
| parallel chunked render with a frame-count check | Remotion Lambda, HyperFrames render | keep ours | `render.sh` is 18 lines, already done. |
| chroma key, sprite cells | [rembg](https://github.com/danielgatis/rembg) (MIT) | keep ours; rembg optional | Flat-magenta keying works with Pillow alone. rembg pulls in onnxruntime and a model download. |
| sound beds, cue effects | media-use (music/sfx assets) | keep ours | Ours is stdlib and locked to timeline cues; media-use only supplies files. |
| grade and mux | [ffmpeg-python](https://github.com/kkroening/ffmpeg-python), [editly](https://github.com/mifi/editly) | keep ours | It is one ffmpeg filter graph in `finish.sh`. |
| review: strips, pop scan, blind ranking | [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) (BSD-3), HyperFrames `measure cuts` | keep ours; PySceneDetect optional | Our cuts come from the timeline, so detection is not needed. |
| 2D math animation | [Manim](https://github.com/ManimCommunity/manim) (MIT), [Lottie](https://github.com/airbnb/lottie-web) (MIT) | not used | Built for vector explainers and UI motion, not painted plates. |

Related agent skills (separate projects, not part of this kit): `hyperframes*` is a parallel HTML-to-video stack, best for titles, captions and kinetic type
over a film (its registry has about 450 blocks). `media-use` supplies music, SFX and voice assets. `reverse-any-video` and
`style-sampling` rebuild a given video or template. They are companions to this kit, not replacements.
Licences marked here are from each project's repository; check one again before adopting it.

## Inspiration for the code-painting path (ideas only; no code or text copied)

| source | licence | what we took | where it lives |
|---|---|---|---|
| fofr.ai, "Painting 1990s anime scenes in Python" (2026-11-20) | article, no code licence stated | paint each plane flat, warp it through one metric camera, one sun vector, depth bands, tapered ink, gouache dabs, 35mm finish, the 1:1 crop audit | `filmkit/paint/*` (our own implementation), [code painting](IMAGE_TOOLS.md#code-painting) |
| [The Last Page](https://github.com/ChetasLua/the-last-page) (ChetasLua, 2026-11-24, commit c41fef3) | **no LICENSE file: all rights reserved** | read for ideas only: form-following stroke repaint with label-clipped edges, per-beat time ranges and a colour script in the brief, a "must not look like" list, a per-frame CPU budget | `filmkit/paint/strokes.py`, `parse_brief`; [LESSONS.md](LESSONS.md) |
| Hertzmann, "Painterly Rendering with Curved Brush Strokes of Multiple Sizes" (SIGGRAPH 1998) | published paper | coarse-to-fine curved strokes placed where the canvas differs from the guide | `filmkit/paint/strokes.py` |
| Vox-style map explainer prompt (a public post, author unnamed) | none stated | the brief behind the vox-map style pack | `filmkit/styles/vox_map`; the post is summarised in our words in [styles/vox-map/SOURCE.md](styles/vox-map/SOURCE.md) (its link was not recorded) |
| [agentiquette.dev](https://www.agentiquette.dev/) (read 2026-11-30) | none found | read for ideas only: beats as feelings, marked keyframes, a dead-zone follow rig, restraint | [notes/agentiquette.md](notes/agentiquette.md), `FK.rig.follow` |
| [sand3d](https://github.com/Sandflow-ai/sand3d) | Apache-2.0 | optional 3D props, imported at run time only, never bundled | `filmkit/model3d.py` |

The Last Page and the fofr.ai article are the same technique family, so one implementation (`filmkit.paint`) serves both.
Neither project's code, text or frames are in this repo. `strokes.py` was written by an agent that was given only a
technique-level spec and the Hertzmann paper, not The Last Page's source. A check of the new
code against The Last Page's engine files found only generic shared names (numpy calls, English words) and small round
decimals (.1 to .8), none of its distinctive constants or function shapes.

## Water studies (ideas only; no code copied)

| source | licence | what a film-kit water shot could borrow | where it lives |
|---|---|---|---|
| [apekshik/anywater](https://github.com/apekshik/anywater) (Apekshik Panigrahi, ASKS 875, read 2026-12-25) | MIT (`LICENSE` in the repo; an earlier note said none) | drive a buoyant camera's heave, pitch and roll from probes on the water surface; bake one wave field and reuse its near-field displacement, whitecap history and spray timing across views; track foam deposits with lifetime, wash-off and sand drainage; keep an analytic fallback and check renders by sampled height and projected camera position | studied only, no code taken; our 2D water is `FK.water` and helper `water` (`FK.surf.*`), see [INDEX.md](../INDEX.md) and [CANVAS.md](CANVAS.md) |

## Staging, tiers and best-of-k sources (v0.8; ideas only, no code or text copied)

| source | licence | what we took | where it lives |
|---|---|---|---|
| [ai-filmmaking-pipeline](https://github.com/JBORRAi/ai-filmmaking-pipeline) (JBORRAi) | none stated | blocking first (z-order, path, continuity), one-camera rule | `filmkit/blocking.py`, [CINEMATIC_GRAMMAR.md](CINEMATIC_GRAMMAR.md) |
| studio-motion-director-skill | MIT | staging check, muted test | `filmkit/blocking.py` |
| Mochizuki (Priyash), CATImage, short-video-production | none stated | hero/simple/still tiers with a camera or particle move on every still, simple prompts on the cheap path with escalation on failure and a cost/quality log, an escalating spend ladder | `filmkit/tier.py`, [../recipes/shot-tiers.md](../recipes/shot-tiers.md) |
| [ViMax](https://github.com/HKUDS/ViMax) (HKUDS) | MIT | k candidates, a vision model picks one | `filmkit/gen/pick.py` |
| PhyDetEx | none stated | a targeted yes/no defect checklist beats a free-form "is this good" | `filmkit/gen/pick.py` |

## Film-making practice from claude-make-an-anime (read 2026-11-25; ideas reimplemented in our own words and code; upstream is MIT, credited)

| source | licence | what we took | where it lives |
|---|---|---|---|
| [claude-make-an-anime](https://github.com/makevoid/claude-make-an-anime) (makevoid) | MIT | stale-art key, pre-spend table, loudness, plugin manifests, plan lint; the rest is prose below | see git history |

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

- Give each shot a single main move, and mix moving shots with still ones.
- When moves follow each other, keep their direction, or hold before changing it.
- Keep the camera quiet while someone speaks, unless the drift is very slow.
- Move along part of an arc; a complete rotation draws attention to itself.
- The shot ahead of a hard cut should be still.
- With a runner in frame, the camera follows that runner, nearer layers slide faster than far ones, and the cut jumps to a different runner.

### Held drawings are legitimate

Anime often keeps one drawing on screen for two or three frames. Look at the first twelve frames in a row before deciding an opening jump is a fault.
If a freeze is deliberate, record it as such (`continuity --allow`) so it is not reported as a defect.

### Effects and clip subjects

- Keep effects inside the painting's world: draw them ahead of the grade, lit like the scene, grounded by a contact shadow (`fx.js`).
- A hit lands through editing: a quick shake, a short flash and a sound, rather than glowing rings or auras.
- Subjects keyed from images or video clips either hold still, or are painted into their plate with the same light and a contact shadow.
- Keep action in code and derive foot motion from distance travelled.

### Review record

Starting rows: ground contact shadow; whether overlays match the light; action and pace (seconds before the action starts);
whether the last frame of one shot continues into the first of the next; the frames just after a flash; size against a known object.
Write "unverified" when only stills were looked at, and watch the film at speed with sound before accepting. A later step could
fill these rows into the `{CHECKLIST}` slot of `review_tmpl.txt`.

### Best-of-k keyframes (v0.8)

- ViMax (HKUDS, MIT): generate k candidates and let a vision model pick one. Idea only; the code in `gen/pick.py` is ours.
- PhyDetEx (no licence, ideas only): a targeted yes/no defect checklist beats a free-form "is this good".

### Process

- Try two representative assets first, the opening hook and the emotional peak, and review them before producing the rest (`--shot` runs just those).
- A builder edits only `shots/<its id>.js` and `art/<its id>*`; the orchestrator keeps `plan.json`, the character sheet and the palette.
- Sign off a shot only when a named review file exists for it.

### Provider lessons

- Pick the low-cost resolution tier by name instead of trusting the provider default, and keep the resolution used for generation apart from the one used for assembly.
- Write down each model's allowed durations and sizes by hand, and compare dimensions with a few pixels of slack (a 480p tier once returned 856x478).
- Do not repeat a POST; treat a COMPLETED status that carries an error as failed.

### Audio ideas deferred until a voice source exists

- Let voice line timing decide shot length, and end each line at least half a second before a cut.
- Lower the bed or music by 6-8 dB while a voice speaks, with 0.15 s of padding either side and 0.2 s ramps.
- Trim and fade a supplied music wav to the film's length, and scan its per-second RMS for nearly silent stretches.

## Shader studies used as material (code reused, MIT, 2026-11-30)

- [gokayfem/glsl-studies](https://github.com/gokayfem/glsl-studies) (MIT, © 2026 Gökay Aydoğan; third-party helper
  notices in its `THIRD_PARTY_NOTICES.md`). It is the one source here whose code a film may run. It is not vendored:
  `filmkit glsl` fetches a pinned commit, and `add` copies a single study into a film with its licence and credit in
  `glsl/NOTICE.md`. See [GLSL_STUDIES.md](GLSL_STUDIES.md).

## Tools named in the X pic (operator ask, 12-13; @0xfflock thread, https://x.com/0xfflock/status/2131940899672510570)
The image is an AI's answer to "what framework would you prefer for motion graphics video made from code". Status per tool:

| Tool in the pic | Status | Why |
|---|---|---|
| HyperFrames (named in the thread, not the pic) | recipe + demo added: [recipes/hyperframes.md](../recipes/hyperframes.md), [examples/hyperframes_demo](../examples/hyperframes_demo/) | HTML to video, deterministic; fills the title, caption and overlay gap |
| Remotion | not worth adding | React video; source-available with a paid company licence, wrong for an MIT kit; HyperFrames covers the same job |
| Motion Canvas | already compared (row above) | TS canvas animation; our compositor has the depth camera, rigs and water it lacks |
| Manim | already compared (row above), not used | math scenes; we draw maths in our own code looks (abc series) |
| Three.js + Remotion | Three.js already in (whale_cloud, [cloud-sea](../recipes/cloud-sea.md)); Remotion part not worth adding | Three.js is our 3D rung; the Remotion wrapper adds only the licence problem |
| FFrames (Rust video generation) | not worth adding | ffmpeg plus our Python and bun render pool already do it; no repo found to verify a licence |
| React + SVG components | not worth adding | `FK.*` canvas and HyperFrames HTML already cover reusable visuals; a React layer is a second runtime |
| Skia | not worth adding | canvas 2D and `filmkit.paint` already draw; Skia is native dependency weight |
| React Three Fiber | not worth adding | a React wrapper over Three.js, which we use directly |
| Remotion springs and interpolation | not worth adding | GSAP easing in HyperFrames and our own tweens give deterministic motion without Remotion |

Only HyperFrames was added; the rest are duplicates of what the kit has or carry a licence or runtime cost with no gain.
