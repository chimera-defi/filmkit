# Outside tools: when to reach for them

**Fourteen outside tools: twelve from one 3D-animation pipeline post (sketch, shape, physics, polish, render), plus dolly and Inception-City, judged against our stack.
Short answer: use ffmpeg now, document the rest, skip most.** Our stack is a 2D canvas engine (`filmkit/canvas`), Playwright frame
capture, ffmpeg, and the Python `filmkit` CLI. See [CANVAS.md](CANVAS.md), [PRIOR_ART.md](PRIOR_ART.md),
[IMAGE_TOOLS.md](IMAGE_TOOLS.md) and `skills/code-animation/SKILL.md`. Rule from PRIOR_ART: add no dependency we do not need.

Checked 2026-11-26: every repo below exists, is not archived, and the licence was read from the repo (API licence field plus the
LICENSE or COPYING file). Nothing here is bundled or installed by the kit.

## Table

| tool | licence (SPDX) | what it gives | reach for it when | not when | fit with our stack |
|---|---|---|---|---|---|
| [three.js](https://github.com/mrdoob/three.js) | MIT | WebGL 3D scene, camera, lights, meshes, loaders | a shot needs true depth: a camera that orbits, a train in a real tunnel | the shot is a painted plate with parallax layers (our default, and the look) | runs in the same Playwright page, so frames capture the same way; shading is not our gouache look without custom work |
| [Blender](https://github.com/blender/blender) | GPL-3.0-or-later (repo COPYING: "GNU General Public License, Version 3"; GitHub reports NOASSERTION) | modelling, rigid-body sim, offline renderer, headless `blender -b` | a one-off prop or turn-table baked to frames, then used as a sprite or clip | a quick shot; the install is large and the render is slow without a GPU (our host has none) | output is PNG frames, which `FK.clip` or a manifest clip can use; keep it out of the repo (GPL) |
| [Bullet Physics](https://github.com/bulletphysics/bullet3) | Zlib (LICENSE.txt: "licensed under the zlib license", except `Extras` and `examples/ThirdPartyLibs`; GitHub reports NOASSERTION) | rigid bodies, constraints, collision, C++ with Python bindings (pybullet) | a prop must stay on a track, roll, fall or stack and the motion cannot be hand-keyed | one prop on one path: a spline and `FK.clipfx.track` do it for free | simulate offline in Python, write positions to a JSON timeline, play them in a shot script; no change to the engine |
| [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) | MIT | fast raycasts and collision queries on three.js meshes | only with three.js, for contact or occlusion tests on heavy meshes | any 2D shot | none without three.js |
| [React Postprocessing](https://github.com/pmndrs/react-postprocessing) | MIT | bloom, grain, depth of field, vignette as React components over three.js | only inside a React and three.js scene | our canvas film: it needs React and a WebGL scene we do not have | none; `image finish` and the canvas grade already cover grain and halation |
| [gl-react](https://github.com/gre/gl-react) | MIT | GLSL shaders as React components (web and native) | a shader-only effect in a React app | us: no React, and a shader adds a second render path | none; a plain WebGL fragment pass on the canvas would be smaller |
| [anime.js](https://github.com/juliangarnier/anime) | MIT | JavaScript tween and timeline library for DOM, SVG, objects | easing and staggered timelines in HTML pages | our shots: they are pure functions of time `t` (see CANVAS.md), and a stateful tween clock breaks frame capture unless it is seeked | already assessed (see [PRIOR_ART.md](PRIOR_ART.md)); our easing helpers cover the need |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | MIT | TypeScript generator-based 2D animation with its own editor and renderer | a diagram or code-explainer film built from scratch | adding it to a film that already uses `filmkit/canvas`: two engines, two timelines | none; a different engine, not a layer. Last push 2026-07-02 |
| [Remotion Skills](https://github.com/remotion-dev/skills) | none found: no LICENSE file in the repo, no `license` in `package.json`; the skills point to Remotion's own licence (`/remotion-license`) | agent skill files (create, render, captions, maps and more) for Remotion, a React video framework | reading for ideas on captions or maps | using Remotion itself: React runtime, and its licence has paid tiers for companies | ideas only, never code (PRIOR_ART rule); do not copy skill text without a stated licence |
| [Tone.js](https://github.com/Tonejs/Tone.js) | MIT | Web Audio synths, effects, scheduling | a generated music or ambience bed, rendered offline with `Tone.Offline` in the capture page | a sound effect or a recorded bed: ffmpeg mixing is simpler and already in the kit | optional; render to a WAV in Playwright, then mix with ffmpeg as for any track |
| [ffmpeg.wasm](https://github.com/ffmpegwasm/ffmpeg.wasm) | MIT (wrapper; the bundled FFmpeg core has its own licence) | ffmpeg compiled for the browser | encoding in a browser tab with no server | us: native ffmpeg is on the host and much faster | none; skip |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | LGPL-2.1-or-later (LICENSE.md: most files LGPL v2.1+; optional parts GPL v2+ when built with `--enable-gpl`; GitHub reports NOASSERTION) | encode, mix, filters (`noise`, `gblur`, `amix`, `sidechaincompress`, `reverb`-style `aecho`) | always: encode, audio mix, grain, a cheap bloom | nothing; check the build's licence flags before shipping a binary | already the encoder; use it for the sound bed and finishing |

## Added 2026-12-07

| tool | licence (SPDX) | what it gives | reach for it when | not when | fit with our stack |
|---|---|---|---|---|---|
| [dolly](https://github.com/0xBreadguy/dolly) | MIT | flat @2x/@4x screenshots mounted on a virtual display and filmed with a simulated macro lens (shallow focus, RGB subpixels, camera keyframes); deterministic 4K 60 fps, ffmpeg export | a UI product-reveal shot, a code-rung shot in [cheap-first](../recipes/cheap-first.md) | anything that is not a flat screen | build from source (Zig 0.14.1 exactly, Mesa EGL/GLES3, libpng, zlib, SDL3, ffmpeg); output is a clip for the manifest. `dolly capture` loads live URLs and `dolly mcp` is unaudited, so do not run it. Verdict: document only. See `skills/dolly` |

## Added 2026-12-18

| tool | licence (SPDX) | what it gives | reach for it when | not when | fit with our stack |
|---|---|---|---|---|---|
| [Inception-City](https://github.com/msavastano/Inception-City) | MIT (LICENSE: Copyright 2026 msavastano) | a folding, dreaming Paris: street hinges bend the city like fabric (fold algebra in `src/core/fold.ts`), glowing fold undersides, nested and crossing folds | an Inception-style folding or morphing city shot, drawn in code at $0 | a full interactive 3D game or physics sim; this repo only ports the fold algebra and a 2D skyline renderer | opt-in canvas helper `inception` (`FK.inception.foldPoint`, `.city`), demo `examples/inception_city`; no Three.js or npm dependency needed |

## Real gaps these could fill

- **Train must enter a tunnel.** Cheapest fix is not 3D: draw the tunnel mouth as a foreground layer over the train, or `g.clip`
  the train to the open side (CANVAS.md, the occlusion lint in CINEMATIC_GRAMMAR.md). Real 3D depth (three.js) is only worth it
  if the camera must move through the tunnel. Verdict: layers first, three.js document only.
- **Props slide off tracks.** The cause is hand-keyed paths with no constraint. A track is a path: put the prop on a spline
  and derive its angle from the tangent. If the motion is a true tumble, stack or roll, simulate in pybullet offline, write
  positions to JSON, replay in the shot script. Blender's rigid-body sim does the same with a heavier install. Verdict: spline
  now (no tool), Bullet document only until a film needs a tumble.
- **No sound bed.** ffmpeg alone covers it: a looped bed, `afade`, `amix`, `sidechaincompress` to duck under narration. Tone.js
  only if we want generated music, rendered to a WAV first. Verdict: ffmpeg now, Tone.js document only.
- **Polish passes (grain, bloom).** `filmkit image finish` and the canvas grade already do halation, grain and chroma at about
  1.6 s per frame (IMAGE_TOOLS.md). ffmpeg `noise` plus `gblur` blended with `screen` is a video-level option. A WebGL shader pass
  (React Postprocessing, gl-react) is faster per frame but adds a render path; not worth it at our frame counts.

## Verdicts

| tool | verdict | one-line reason |
|---|---|---|
| FFmpeg | use now | already the encoder; covers sound bed and cheap polish |
| Tone.js | document only | useful for generated music, not needed for a bed |
| Bullet Physics | document only | right tool for tumbles and stacks; no film needs it yet |
| three.js | document only | only for a camera that truly moves in depth |
| Blender | document only | offline props to frames; heavy, GPL, no GPU here |
| three-mesh-bvh | skip | needs three.js, nothing 2D to query |
| React Postprocessing | skip | needs React and three.js; we have grain and bloom |
| gl-react | skip | React-only, second render path |
| anime.js | skip | time-driven shots do not want a tween clock (assessed separately) |
| Motion Canvas | skip | a competing engine, not a layer |
| Remotion Skills | skip | no licence stated; ideas only |
| ffmpeg.wasm | skip | native ffmpeg is faster and present |
| Inception-City | helper added | MIT fold algebra ported to `inception` helper; 2D canvas demo, no Three.js runtime |
| dolly | document only | flat UI screenshots filmed as a product reveal; build from Zig source, `dolly mcp` unaudited |

No wrapper was added for those twelve: no gap needs more than an existing ffmpeg call or a spline, and an optional wrapper
would only wrap pybullet, which no film uses yet. Inception-City (added 2026-12-18) is the one linked tool since then that
became a real opt-in render helper.
