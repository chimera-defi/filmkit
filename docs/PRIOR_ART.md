# Prior art: what we reuse, wrap or keep

**Nothing else does brief to painted layers to capped generation to review for this look, so the kit keeps its own
small pieces and borrows ideas, never code, from the sources credited at the end.**

Surveyed 2026-11-24 against common agent skills for video and well-known open-source projects. The question for each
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

Related agent skills (separate projects, not part of this kit): `hyperframes*` is a parallel HTML-to-video stack, best for titles, captions and kinetic type
over a film (its registry has about 450 blocks). `media-use` supplies music, SFX and voice assets. `reverse-any-video` and
`style-sampling` rebuild a given video or template. They are companions to this kit, not replacements.
Licences marked here are from each project's repository; check one again before adopting it.

## Inspiration for the code-painting path (ideas only; no code or text copied)

| source | licence | what we took | where it lives |
|---|---|---|---|
| fofr.ai, "Painting 1990s anime scenes in Python" (2026-11-20) | article, no code licence stated | paint each plane flat, warp it through one metric camera, one sun vector, depth bands, tapered ink, gouache dabs, 35mm finish, the 1:1 crop audit | `filmkit/paint/*` (our own implementation), [code painting](IMAGE_TOOLS.md#code-painting) |
| [The Last Page](https://github.com/ChetasLua/the-last-page) (ChetasLua, 2026-11-24, commit c41fef3) | **no LICENSE file: all rights reserved** | read for ideas only: form-following stroke repaint with label-clipped edges, per-beat time ranges and a colour script in the brief, a "must not look like" list, a per-frame CPU budget | `filmkit/paint/strokes.py`, `parse_brief`; [LEARNINGS_LAST_PAGE.md](LEARNINGS_LAST_PAGE.md) |
| Hertzmann, "Painterly Rendering with Curved Brush Strokes of Multiple Sizes" (SIGGRAPH 1998) | published paper | coarse-to-fine curved strokes placed where the canvas differs from the guide | `filmkit/paint/strokes.py` |
| Vox-style map explainer prompt (a public post, author unnamed) | none stated | the brief behind the vox-map style pack | `filmkit/styles/vox_map`; the post is summarised in our words in [styles/vox-map/SOURCE.md](styles/vox-map/SOURCE.md) (its link was not recorded) |
| [sand3d](https://github.com/Sandflow-ai/sand3d) | Apache-2.0 | optional 3D props, imported at run time only, never bundled | `filmkit/model3d.py`, [SAND3D_ASSESSMENT.md](SAND3D_ASSESSMENT.md) |

The Last Page and the fofr.ai article are the same technique family, so one implementation (`filmkit.paint`) serves both.
Neither project's code, text or frames are in this repo. `strokes.py` was written by an agent that was given only a
technique-level spec and the Hertzmann paper, not The Last Page's source. A check of the new
code against The Last Page's engine files found only generic shared names (numpy calls, English words) and small round
decimals (.1 to .8), none of its distinctive constants or function shapes.
