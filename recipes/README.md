# Recipes

**Step-by-step methods for jobs the kit does not do in one command.** Each was used on a real film. For a tool by
problem, see [../INDEX.md](../INDEX.md).

| recipe | use it when | cost |
|---|---|---|
| [walk-cycle.md](walk-cycle.md) | a character must walk with planted feet: one 8-pose sheet, driven by distance | about $0.01 |
| [rigid-vehicle.md](rigid-vehicle.md) | a train or car must not morph: code it in true perspective over an empty generated plate | $0.03 for the winner |
| [enter-occluder.md](enter-occluder.md) | a code-drawn prop must go INTO a painted opening (tunnel, door): segmented mattes, perspective depth, inside/outside split at the opening's plane | $0 |
| [chatgpt-images.md](chatgpt-images.md) | many keyframes or redraws in one batch from ChatGPT Instant, when a signed-in browser is available | $0 on a ChatGPT plan |
| [media-route.md](media-route.md) | a still, a clip or a music track from code with no browser, a delivery log, and Flow downloads picked up from a synced folder | $0.0085 a still, $0.056 a second of 720p clip, $0.06 a track |
| [google-flow.md](google-flow.md) | video clips from plan credits in Google Flow: text, frames or a character sheet (Ingredients) | about $0.25 a clip in plan credits |
| [video-model-film.md](video-model-film.md) | realistic footage, or the same character across many clips, cut and checked in code | $0.15-0.60 a clip |
| [port-old-film.md](port-old-film.md) | a film on its own engine moves onto the kit, proven unchanged first | $0 |
| [cheap-first.md](cheap-first.md) | before any paid call: code or Three.js first, a 360p test before 720p, stop at the first repeat miss, a cache and a budget gate | $0 (rules only) |
| [shot-tiers.md](shot-tiers.md) | a short brief must become a cheap film that does not read as a slideshow | $0 (rules only) |
| [cloud-sea.md](cloud-sea.md) | a shot needs real volumetric clouds and light (a lit 3D object over a backlit cloud sea); our own raymarcher, live page and film from one scene | $0 (CPU only) |
| [playable-ride.md](playable-ride.md) | a viewer must steer onto a moving subject: one course clock, steady camera, forgiving jump, slow-player test | $0 |
| [hyperframes.md](hyperframes.md) | a title card, caption track, lower third or kinetic-type overlay is faster as HTML than `FK.*` text; has the render pipeline, alpha overlay and the upstream gap list | $0 |
| [method.md](method.md) | the whole hand-built method: reference strip, defects table, keyframes first, per-shot motion, three-reviewer loop | $1.09 (reference film) |

- Camera and shot grammar (depth layers, focus, continuity): [../docs/CINEMATIC_GRAMMAR.md](../docs/CINEMATIC_GRAMMAR.md).
- Tools these recipes use: `filmkit/gen` (keyframes, clips, routing), `filmkit/canvas` (compositor), `filmkit/review`
  (strips, reviewers); [../docs/CANVAS.md](../docs/CANVAS.md), [../docs/DESIGN.md](../docs/DESIGN.md).
- Figures cite their source; anything uncited was not measured.
- Staging check before paying for art: `python3 -m filmkit blocking FILM` lists occlusion errors and support, direction, focal and dead-shot warnings; rules and `lint_ok` override in [../docs/CINEMATIC_GRAMMAR.md](../docs/CINEMATIC_GRAMMAR.md#blocking-lint-staging-checks-before-any-paid-call).
