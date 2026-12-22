# tools16: "Sixteen tools" showcase film (2026-12-05)

33 s, 1920x1080, 30 fps, 16:9, with code-made sound. Eight glossy die-cut stickers (one per recommended tool, with a short caption)
peel onto a dark brushed-steel slab; the camera crane ends on the 4 x 2 grid and "All links in the description"; a credits card closes it.
The tool evaluation behind it (`FILMKIT_16_TOOLS.md`) was dropped from the repo; read it from git history (`git show 88997eb:FILMKIT_16_TOOLS.md`). Final film: `out/tools16.mp4`.

## Render
```bash
./build.sh      # needs node, ffmpeg, python3 + numpy; HF_CLI overrides the HyperFrames launcher path
```
Steps: `hyperframes render --quality delivery` of `proj/` (about 6 min on 12 CPU cores, no GPU: headless Chrome draws WebGL in software) ->
`audio/make.py` writes the sound (numpy, seeded) from the landing times in `proj/scene.js` -> FFmpeg finish (vignette, fine grain,
loudnorm, AAC) -> `out/tools16.mp4`. Everything in the picture is a pure function of time (`hf-seek`), so a re-render is identical.
Check loop while editing: `cd proj && node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs check`, then `snapshot --at 0,3,25.5`.

## What is in the folder
- `proj/`: the HyperFrames project. `index.html` (one WebGL canvas plus timed captions and credits), `scene.js` (stickers, peel, steel, camera; exports the `SHOTS` table),
  `lib/three/` (three.js r187, MIT, only the two core files, no addons), `assets/fonts/` (Inter, OFL). `SPEC.md` is the design, `BUILD_NOTES.md` the build log (Codex).
- `audio/make.py`: bed, peel rasp, landing tack, pull-back sweep, settle note.
- `IDEAS.md`, `STORY.md`: the ask and the beats. `REVIEW.md`: the independent review.
- `out/`: `tools16.mp4` is kept; `raw.mp4`, `sound.wav`, `landings.json` are build intermediates (git-ignored).

## What each tool did in this film
| Tool | Role here |
|---|---|
| HyperFrames | spine: timeline, seek protocol, render, `check`, `snapshot` |
| three.js | all 3D: steel slab, sticker materials (clearcoat, iridescent foil), CPU page-curl peel, strip-light environment, camera |
| FFmpeg | vignette, grain, loudness, mux, contact sheets, ffprobe |
| rembg | tried (venv, CPU) on a real JPEG; not used in the film because every sticker is drawn with alpha in code |
| Blender MCP, Lottie, Impeccable, MengTo Skills | shown as stickers and credited; not installed or used for the build (no Blender binary on this host; skills are read, not installed) |
| Remotion, Real-ESRGAN, EffectCraft, ComfyUI, unslop, Taste Skill, Hallmark | evaluated only (see the tool file) |

## Build record
Direction, spec, checks, frame review: Claude (Iris). Scene code: Codex `gpt-6.2-sol` (high), two rounds (the second fixed steel ground, foil, wordmark fit, caption clearance, grid size, credits).
Director edits after round 2: wordmark scale (uniform fit, looser tracking). Independent review: see `REVIEW.md`.
