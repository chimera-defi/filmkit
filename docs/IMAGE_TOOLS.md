# Image tools: which route for which job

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
| code painting | `filmkit image paint-scene NAME OUT [--layers DIR]` ([PAINT.md](PAINT.md)) | $0 | 17-21 s and 1.7 GB peak per 2048x1152 plate | exact geometry, deterministic | plates whose perspective must be right and which you want as parallax layers |
| 3D prop (optional) | `filmkit.model3d` over sand3d ([assessment](SAND3D_ASSESSMENT.md)) | $0, 1 GB install | 1.3-1.6 s per 2048x1152 view | cel-flat, needs the paint pass | rigid props that turn or must sit on a plate's perspective |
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

Code painting follows the technique in fofr.ai's "Painting 1990s anime scenes in Python" (2026-11-20). Our code is
written from scratch; see [PAINT.md](PAINT.md).
