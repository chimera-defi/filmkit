# Independent review of tools16 (2026-12-05)

Reviewer: Claude Fable 5.2 (`claude-fable-5-2`), read-only, given the mp4, the project and the ask; not shown the director's conclusions. Non-Grok.
Verdict on the first full render: **fix first**. Findings and what was done (second render is the kept `out/tools16.mp4`):

| # | Finding (first render) | Severity | Action |
|---|---|---|---|
| 1 | Hairline through every lowercase "e" (weight 900 requested of a 400-only Archivo Black; Chrome faux-bolds) | high | Fixed: weight 400 in `scene.js` and `index.html` |
| 2 | "MengTo / Skills" lines collide (pitch 166 px for 190 px type) | high | Fixed: pitch 190, 0.88 scale; checked at 17.6 s |
| 3 | Vignette about 40 % instead of the SPEC's 8 % (`PI/7`) | medium | Fixed: `PI/16`; corner luma 67 vs 73 raw (about 7 %) |
| 4 | Credits card static and near-black for 4 s (mean luma 13) | medium | Fixed: stickers fade out first, steel kept at 55 %, light sweep keeps moving; mean luma 34 |
| 5 | Stickers pop in on one frame before the peel | medium | Fixed: 0.35 s drop-in with the shadow fading up |
| 6 | Lottie wordmark washes out as the light sweep crosses it on the grid (contrast 7.1 to 2.1) | low | Not fixed |
| 7 | Peel flap reads as a rigid grey sheet; full-footprint shadow from frame 1 | low | Not fixed (shadow now fades in; flap unchanged) |
| 8 | Loudness -18.8 LUFS vs -16 target | low | Fixed: two-pass loudnorm, now -16.9 LUFS, true peak -1.1 dBFS (target -1.5 not met; limiter would need a re-encode of the bed) |
| 9 | Grid sits 50 px from the top edge; HyperFrames wordmark smallest | low | Not fixed |
| 10 | 2-3 frame rest before the landing bounce | nit | Not fixed |

Held up in the review: captions up at frame 0, whole, clear of every sticker by about 90 px and readable at 390 wide; no flicker around the eight landings;
sound onsets within 5 ms of the landings; no clipping or silence gaps; none of the banned looks (glow, glass, pills, numbered labels, corner logo);
credit claims true (HyperFrames 0.10.15 render tag, vendored three.js import, FFmpeg finish, Codex gpt-6.2-sol build of `proj/`).

Open judgement calls (left as the SPEC has them): "Not affiliated with any tool shown." and the model credit on the card; the iridescent foil on the poster frame is physical sheen, not a gradient fill;
caption cap height is about 70 px (font size 96 px). The second render was checked by the director (frames, contact sheet, ffprobe, ebur128), not re-reviewed.
