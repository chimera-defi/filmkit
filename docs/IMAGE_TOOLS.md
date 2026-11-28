# Image tools: which route for which job

**Draft free or with gpt-image-2, pay for flare only where faces or style must be best, paint rigid geometry in code,
and run `finish` on every frame.** The table gives each route's cost, speed and use.

Every number below came from a command on our host (12-core Linux, no GPU), from film `cost.log` files, or from the bench in
`filmkit/gen/models.json`. Where the logged price differs from the bench, the table gives the logged one: the router's
`models.json` prices are list prices at the bench's size. Costs are per image, in USD, at the provider's price when measured. Quality is the bench's
1-5 score for our gouache film look.

| route | how | cost | speed | quality | use it for |
|---|---|---|---|---|---|
| ChatGPT Instant batch | `python3 -m filmkit.gen.chatgpt REQUESTS --out DIR` ([recipe](../recipes/chatgpt-images.md)) | $0 extra on a ChatGPT plan | about 70 s an image, one worker per batch | strong; check each image (HAZE flag) | drafts, many keyframes, redraws with attached references, when a browser session is available |
| gpt-image-2 (API) | `filmkit image gen PROMPT OUT` (default route) | $0.0085 | 22.8 s (bench) | 4.5 | the default paid image: keyframes, pose sheets, walk-cycle sheets |
| gpt-image-2.6-flare | `filmkit image gen PROMPT OUT --route flare` | $0.09-0.11 logged (median $0.101 over 28 film calls; the bench lists $0.0265) | 13.2 s (bench) | 5.0 | hero frames where faces and style must be best; about 12x the logged price of gpt-image-2 |
| other bench models | `filmkit.gen.route.table("image")` | $0.019-0.08 | 13-57 s | 2.5-3.75 | rarely; none beats gpt-image-2 on cost at quality ≥ 4.5 |
| edit an image | `filmkit image edit IN PROMPT OUT` | $0.0085 | about 30 s | keeps the composition | changing light, weather or a detail on an existing frame |
| keying | `filmkit image key IN OUT [--key ff00ff]` | $0 | 0.69 s at 1536x1024 | clean on a flat key colour | cut-outs from images generated on magenta |
| local upscale | Pillow `resize(..., Image.LANCZOS)` or ffmpeg `scale=...:flags=lanczos` | $0 | 1.9 s for 2x of 1536x1024 | soft, no new detail | final size only; `finish()` after it hides the softness |
| finish | `filmkit image finish IN OUT [--seed N]` | $0 | 1.6-1.7 s per 1536x1024 frame | film halation, grain, chroma | any frame, generated or coded; seed per frame for video |
| code painting | `filmkit image paint-scene NAME OUT [--layers DIR]` ([below](#code-painting)) | $0 | 17-21 s and 1.7 GB peak per 2048x1152 plate | exact geometry, deterministic | plates whose perspective must be right and which you want as parallax layers |
| 3D prop (optional) | `filmkit.model3d` over sand3d ([traps below](#3d-props)) | $0, 1 GB install | 1.3-1.6 s per 2048x1152 view | cel-flat, needs the paint pass | rigid props that turn or must sit on a plate's perspective |
| crop review | `filmkit image crop-review IN OUT` | $0 | 0.35 s for a 2048x1152 frame | — | checking texture and edges at 1:1 before you accept a frame; `make` writes `review/crops.jpg` |

## Notes

- **The edit endpoint.** ApiMart's `/v1/images/edits` refused gpt-image-2 with "`/v1/images/edits` only supports Grok
  image models", and the bench has no Grok image model. So `filmkit image edit` sends gpt-image-2 a generation request
  with the input as a reference image (`image_urls`). One live test: $0.0085, 30 s, composition kept. The output size
  follows the requested `size`, not the input, so ask for the input's aspect.
- **Cheapest first.** Draft with ChatGPT Instant when a signed-in browser is available, then gpt-image-2. Pay for flare only
  where the bench gap (faces, style) shows on screen.
- **Generated vs coded.** Generation is for what deforms or needs painterly invention: characters, foliage, water, skies.
  Code painting and 3D are for rigid geometry: rails, walls, vehicles, lanterns. See `recipes/rigid-vehicle.md`.
- **Finish everything.** Run `finish()` over coded and generated frames alike so they share one film surface.

## Code painting

`filmkit/paint` and `filmkit image`, since v0.5. Technique credit: fofr.ai, "Painting 1990s anime scenes in Python"
(2026-11-20). We use the technique only: paint each plane flat, warp it through one metric camera; one sun vector; depth
bands with tapered ink; gouache dabs; a 35mm finish; a crop-audit loop. The code is our own, numpy and Pillow.

| command | what it does | time |
|---|---|---|
| `python3 -m filmkit image paint-scene platform out.png [--seed N] [--layers DIR]` | renders the one scene, as far, mid and fg RGBA layers | 16-25 s at 2048x1152 (measured 16.2 s, 17-21 s and about 25 s in separate runs) |
| `image finish IN OUT [--seed N] [--strength S]` | the film finish on any image: halation, corner fringing, tone shoulder, clumped grain, YIQ, tape jitter | 1.6-1.7 s at 1536x1024 |
| `image crop-review IN OUT` | the full frame plus 1:1 crops at the busiest, brightest and darkest regions; look at it before shipping (`make` writes `review/crops.jpg` from a mid-film frame) | 0.35 s |
| `paint.strokes.repaint(guide, labels, mask, radii, seed, angle)` / `image repaint IN OUT [--labels L.png] [--seed N]` | coarse-to-fine curved brush strokes along the forms (bristle streaks, dry tails, confined by labels); method: Hertzmann 1998 | about 31 s at 2048x1152, one core |
| `image key`, `image gen`, `image edit` | wrappers for `cut.key` and `Gen.image` (`edit` is `image` with the input as the reference; `gen.py` has no separate edit endpoint) | see the table above |

The audit loop caught these flaws, each with its fix:
- a symmetric tunnel: an off-axis camera;
- grid paving: Voronoi stones;
- striped noise: square-celled noise only;
- washed corners: vignette and fog;
- misaligned shadows: one sun vector.

`examples/paint-platform` uses the scene in a shot. A rendered 2048x1152 parallax frame costs about 1.9 s of CPU;
render budget and throughput are in [LESSONS.md](LESSONS.md).

## Best of k keyframes (the judge)

`make --pick 3` (or a shot's own `k`, which the tier rules fill, or `plan.keys.k`; 1 to 3, `--pick` wins) makes up to k candidates per plate and keyed sprite as `art/<tag>_c1.png`..,
asks a judge a fixed yes/no checklist about each, and keeps the best as `<tag>.png` with `<tag>.pick.json` beside it.
Look at `review/picks.jpg` (winner outlined green; red means a hard question still fails). Each extra candidate is
priced in the `make --dry` table and counted against `caps.total` before any call. Without `FILMKIT_JUDGE` k stays 1.

The checklist is built from the kind of shot, never free-form: plates ask for an empty scene, no text or watermark (both
hard), a clear foreground/midground/background, a level camera; sprites ask for a flat magenta background and a complete
subject (hard), correct hands and feet; props ask for one object (hard) resting on a surface. Add shot-specific questions
with `"check": ["does the train sit in front of the tunnel mouth"]` on a shot (soft). A candidate failing a hard question
loses to any that does not; if all fail, one more round of k is made, the least-bad is kept and the shot is listed under
REPORT.md "Needs your eyes".

Judge contract: env `FILMKIT_JUDGE` names a program. It gets JSON on stdin `{"image": "/path.png", "questions": ["..."]}`
and prints `{"answers": [true, false, ...]}`, one boolean per question (yes = true), within 30 s. A nonzero exit,
timeout or malformed reply stops the pick with an error; it never counts as a pass. Keep keys out of stdout and stderr.

Example judge (any vision CLI that takes an image path and prints text; here `my-vision` is a placeholder):

```python
#!/usr/bin/env python3
import json, subprocess, sys
d = json.load(sys.stdin); ans = []
for q in d["questions"]:
    out = subprocess.run(["my-vision", d["image"], f"Answer only yes or no. {q}?"], capture_output=True, text=True, timeout=25)
    ans.append(out.stdout.strip().lower().startswith("yes"))
print(json.dumps({"answers": ans}))
```

### Ready-made judge (v0.9.1)

`FILMKIT_JUDGE='python3 -m filmkit.judges.cli_judge'` (run from the kit root, or with it on PYTHONPATH) judges with a vision CLI, one call per image
for the whole checklist. Pick the CLI with env `FILMKIT_JUDGE_CLI`: `claude` (default; `claude -p --model haiku`, reads the PNG with its Read tool)
or `agy` (`agy -p ... --model gemini-4-hydrogen-medium --effort medium`, reads the file itself). Both were checked on real PNGs
(2026-11-26): each answered a 3-question checklist correctly. `FILMKIT_JUDGE_MODEL` overrides the model, `FILMKIT_JUDGE_TIMEOUT` (default 25 s, capped at 28 s because the pick kills a judge at 30 s)
the call limit. The judge answers per image; the winner is chosen by pick.py's scoring. Failures print the exit code or a short reason, never the CLI's output.

FILMKIT_JUDGE is a program path plus arguments, never a `NAME=value` prefix; its errors report the exit code only, not its output.

## must_show in the pick checklist (v0.9)

Each plan shot may carry `must_show: [nouns]` (filled from its beat: tunnel, viaduct, red train ...). The words go into the plate and cast
keyframe prompt, and each becomes a hard question "does the image clearly show X" for the judge, so a plate with no tunnel is rejected.
A `lighting` clause (dusk, night, dawn ...) is added to the prompt and overrides any light the style line names.

## Google Gemini (direct API)

`filmkit/gen/google.py` (`Gemini(Provider)`) calls `generativelanguage.googleapis.com` `:generateContent` synchronously and adapts the inline PNG reply onto `Gen`'s submit/poll/cost-log flow.

- **Key:** `GEN_API_KEY` env var or `~/secrets/gemini_api_key` (mode 600); never printed, logged, or committed.
- **Provider selection:** set `GEN_PROVIDER=gemini` (defaults to `gemini-3.1-flash-image` when `model=None`) or pass a `gemini-*` / `nano-banana*` model name to `Gen.image`; default stays `apimart`.
- **Models:** `gemini-2.5-flash-image`, `gemini-3.1-flash-image`, `gemini-3-pro-image`, `nano-banana-pro-preview`, `gemini-3.1-flash-lite-image` (image `generateContent` with `inlineData` refs and `imageConfig.aspectRatio`; no veo/imagen on this key).
- **Routing and cost:** all 5 rows in `filmkit/gen/models.json` have `quality: null` and `note: "unmeasured"`, so `route.pick` never picks them automatically. Since `usageMetadata` reports tokens, per-image cost uses the `models.json` price table and defaults to `$0.04` labelled `estimate` in `cost.log`.
- **Live probe (2026-11-26):** one probe of `gemini-3.1-flash-image` returned HTTP 429 (`generate_content_free_tier_requests`, `limit: 0` on Free Tier); a billed Gemini API key is required for live generation.

## 3D props
- sand3d works in millimetres: give the Blender camera a bounded clip range (`clip_end = 1e7` tears coplanar parts). bpy 4.5 needs Python 3.11.
- Blender camera columns are (right, up, -forward); FOV `2*atan(w/2/fl)`. FLAT light with outlines keeps palette colours; STUDIO reads as dark plastic.
- FLAT hides cut-through windows: give openings a dark inner material. Same build gives pixel-identical frames; compare pixels, not PNG bytes.
