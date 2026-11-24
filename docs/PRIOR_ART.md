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
