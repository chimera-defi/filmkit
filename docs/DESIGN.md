# filmkit design

Goal: let anyone make a high-quality short video cheaply by mixing four things, using the cheapest
one that passes: (1) code (deterministic compositing, rigs, camera moves), (2) image models,
(3) video models, (4) free textures and open-source assets.
Origin: a 2026-11 hand-built anime-style short (canvas engine + ChatGPT keyframes + veo clips). The film
engine stays as it is; filmkit extracts only the generic parts.

## Line budget
Python part under about 800 lines (+ one JSON data file); the canvas compositor has its own budget (`docs/CANVAS.md`: core 445, helpers 282 in `filmkit/helpers/`, opt-in). One module = one idea, max
~250 lines. If a module grows past that, split it or cut features. No framework, no plugin system.
Dependencies: Python 3.10+, `requests`, Pillow, ffmpeg/ffprobe. Canvas only: Node 18+, Playwright, Chrome or Chromium.
Current size: Python 473 lines (`wc -l filmkit/*.py filmkit/*/*.py`).

## Modules
| module | job | budget | state |
|---|---|---|---|
| `gen/route.py` | pick cheapest bench model with quality >= floor; `models.json` is the bench data | 40 | done |
| `gen/gen.py` | provider-agnostic client: submit, async poll, download, cost log, key from env/file | 150 | done |
| `timeline.py` | timeline.json schema, validator, `cue()` lookup | 100 | done |
| `cut/camera.py` | smoothstep zoom/pan over a still as an ffmpeg filter; 1:2:4 parallax speeds | 80 | done |
| `cut/render.py` | timeline -> mp4: moves on stills, clips trimmed, concat, end fade, audio mux | 100 | done |
| `review/strip.py` | reference vs cut contact sheets stacked in one JPEG | 60 | done |
| `canvas/` + `rig/` (JS) | deterministic 2D compositor, rig helpers, Playwright renderer with chunked parallel render; API in `docs/CANVAS.md` | 430 (actual 445) | done, tested |
| `helpers/` (JS) | opt-in look, rail, fold, face, particles (manifest `"helpers"`) | 300 (actual 282) | done, tested |
| `cut/key.py`, `cut/cells.py` | magenta key to RGBA, plate fade; pose sheet to scaled cells + manifest cycle | 120 (actual 120) | done, tested |
| `__main__.py` + `template/` | `python -m filmkit new NAME`: a film dir that renders at once | 60 (actual 32) | done, tested |
| `review/` | strips, per-shot camera check, reviewer prompt template, 3-reviewer launcher | 120 | done |
| `cut/finish.sh` | one-pass film look (bloom, grain, vignette, grade) + AAC mux | 12 | done |
| `cut/audio.py` | cue-locked sound: read `cues`, place samples/synth on a track.wav (39 lines, tested) | 100 | done |

## Pipeline
1. Storyboard: shot list with timings in `timeline.json` (reference cut times if copying a style:
   write them from a strip of the reference).
2. Keyframes: `Gen.image(tag, prompt, refs=[character_sheet])`, one per shot, 16:9. A character
   sheet passed as `refs` is what keeps faces and palette stable. Cost log row per call.
3. Motion decision per shot, in this order: (a) camera move over the still (free, `camera.py`);
   (b) code motion on the still (rigs, parallax layers, water, from `canvas/`; free);
   (c) a video-model clip via `Gen.video` ONLY where code motion is weak (faces blinking, hands,
   fabric, animals running). Clips are 5-8 s and cost 8-14x a keyframe.
4. Timeline + cues: shots, transitions, `end_fade`, absolute `cues` that both picture and audio read
   (`timeline.cue(t, name, shot_id)` gives shot-local seconds; never hard-code a time).
5. Render: `bash filmkit/canvas/render.sh DIR out.mp4` (every shot kind; the scaffold's `render.sh` wraps it), or
   `render.render("timeline.json", "cut.mp4")` for stills and clips cut by ffmpeg only; the validator runs first and
   refuses a gap, overlap, missing file or bad cue.
6. Strip check: `python -m filmkit.review.strip ref.mp4 cut.mp4 sheet.jpg` then look at the sheet (cut
   rhythm, palette order, one warm accent per shot, camera present in every wide). Fix, re-render.
   Only the cut's own shots are re-generated; `Gen` skips any tag whose file exists, so reruns cost 0.

## Model routing
From our bench, `filmkit/gen/models.json`; quality is a 0-5 rubric score, cost in USD. `route.pick(kind, min_quality)` picks the cheapest that passes.

Images (rubric: style, faces/emotion, text-free, clean edges):
| model | q | $/img | note |
|---|---|---|---|
| gpt-image-2 | 4.5 | 0.0085 | default: cheapest at q >= 4.5; verified live |
| gpt-image-2.5-flare | 4.5 | 0.0261 | |
| gpt-image-2.6-flare | 5.0 | 0.0265 (bench; logged ~0.10) | best; fast (13 s); use for hero keyframes and character sheets |
| gpt-image-2.6-sunburst | 5.0 | 0.0265 | same quality, slower (30 s) |
| qwen-image-3.0-pro, flux-3-image, seedream-5-0-pro | 3.25-3.5 | 0.029-0.038 | fail the style bar; do not use |
Video (8 s clip cost; rubric: fidelity to keyframe, motion, no morphing):
| model | q | $/s | $ per 8 s | note |
|---|---|---|---|---|
| wan2.6-i2v-flash | 2.83 | 0.017 | 0.13 | cheapest, fails: background drifts, shapes change |
| veo3.1-fast | 4.00 | 0.018 (at $0.14; $0.075 at $0.60) | 0.14 billed 2026-11-25; 0.60 billed 2026-11-26 and 11-27 | was the default as the cheapest that passes; at $0.60 Hailuo is cheaper, so pin veo3.1-fast for 8 s motion shots; natural blink; verified live |
| MiniMax-Hailuo-2.3-Fast | 4.17 | 0.025 | 0.20 (0.1488 per 6 s billed 2026-11-29) | most faithful, little motion; was down once (service_unavailable); image-to-video only, needs `first_frame_image` (HTTP 400 without it, 2026-11-29) |
| kling-v3 (std) | 4.33 | 0.067 | 0.54 | liveliest; use when motion matters more than price |
| kling-v4-flash | 4.00 | 0.086 | 0.69 | slight face and scene shift |
| veo3.1-quality | 4.00 | 0.125 | 1.00 | same score as fast at 7x price: never |
Every row, including models not listed here: `python3 -c "from filmkit.gen import route; print(route.table('video'))"` (or `'image'`).
Rule: `route.pick(kind, min_quality)` returns the cheapest model at or above the floor; the table is
data, re-run the bench and replace `models.json` when models change. Bench sample sizes are small
(4-13 runs per model); treat scores as ordering, not precision, and judge your own takes. Measured cost (the first film project's `cost.log`, 27 rows, retries included) = $3.33. Logged
2.6-flare keyframes cost about $0.09-0.11 each, ~4x the bench figure in models.json ($0.0265), so
plan with the logged number: 13 keyframes ~ $1.3, each veo3.1-fast clip +$0.14 (billed 2026-11-25 price; $0.60 since 2026-11-26). A 40 s film is
not proven under $2 once any clips are added.

## Provider layer
`Gen(provider=ApiMart())`. A provider implements `submit_image`, `submit_video`, `poll` (about 30
lines each). Key: `GEN_API_KEY` env var, else `~/secrets/<provider>_api_key`; never printed,
never logged, never in a timeline. Base URL: `GEN_BASE_URL`. Cost log: tab-separated
`tag model cost state`; `gen.total_cost()` sums it.

## timeline.json (see `timeline.py` docstring; example in `examples/`)
`fps w h duration audio shots[{id start end src|clip|draw move[6] in{type,dur}}] end_fade cues{name: sec}`.
Single source of truth; shots must tile 0..duration exactly.

## What is unique
- Cheapest-model-that-passes routing built on a published rubric bench, not on brand names; a
  routing table you can regenerate.
- Code first, model second: every shot is a still plus deterministic motion; paid video is the
  exception, justified per shot. Result: stills + camera moves cost about $1.3 per 13 keyframes (logged prices); every clip adds $0.14 at the 11-25 price ($0.60 billed 11-26 and 11-27).
- Timeline-as-contract: one JSON drives picture, sound and validation; cue times are read, never typed.
- Strip check against a reference as a first-class step, so style matching is reviewed, not guessed.
- Idempotent, cost-logged generation: re-running a pipeline never pays twice.
- Pure-function shots (canvas): any frame renders in any order, in parallel, reproducibly (tested: two processes give identical bytes).

## Non-goals
No GUI, no editor, no model hosting, no prompt-library, no art in the repo (bring your own or use
CC0 textures; record the licence next to each asset). No film-specific art or story.

## Risks / open items
- Film-only libs now ported as generic modules (old engine -> film-kit): form shading (`helpers/look.js`, with haze, shafts, dapple),
  rail trains (`helpers/rail.js`), the paper-bird fold (`helpers/fold.js`: `bakeCycle` + `fold`, no seal specifics), face strokes
  (`helpers/face.js`; all opt-in via the manifest `"helpers"` key) and pre-blurred plates for rack focus (`FK.plate({blur})`, `FK.blurred`). Left in the film: its shot
  tables, sprite-name regexes, the seal engraving and the per-character sad-face coordinates.
- Only one provider adapter exists: every model in `models.json` is served through ApiMart, so a second adapter
  waits for a model that is not. The adapter shape is untested against a second API.
- `Gen.image` ran live on 2026-11-22 (gpt-image-2, 1672x941 PNG, 19.7 s, $0.0085 logged) with no changes;
  `Gen.video` ran live on 2026-11-23 (veo3.1-fast, 8 s from a 3 MB PNG key, 1280x720 24 fps 7.93 s with audio, 86 s,
  $0.14 logged) with no changes. Offline tests cover routing, validator, render, strip.
- Bench numbers are small-sample; veo vs Hailuo ranking is a judgment call.
