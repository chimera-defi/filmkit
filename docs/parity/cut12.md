# Cut 12 renders bit-exact from kit main

The cut 12 film (its own repo, not shipped here) was re-rendered with its vendored engine replaced by kit main cc87673
(`FILMKIT=<kit>/filmkit bash render.sh out.mp4 3`), then compared with its own render `out/film_raw.mp4`.
- Frames: 1314 and 1314, 1920x1080, 30 fps. Render wall time 2:32 on 3 jobs.
- Every frame: ffmpeg psnr mse mean 0.0000, max 0.0000; 0 of 1314 frames differ at all.
- `filmkit.review.same` at 24 times across the film: 0.000 at every time (`cut12_same.log`).

Why: `filmkit/canvas/*` and the 11 helpers on main are byte-identical to the film's vendored copy (kit commit 88efa3c).
main adds only `filmkit/gen/chatgpt.py`, which the render does not load. A checkout on the old `rigid-vehicle` branch
showed differences because that branch predates the helpers.
