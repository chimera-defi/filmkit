---
name: match-cut
description: Use when making a match-cut video from still images, where one shape (a circle: moon, coin, clock, plate, planet) stays fixed in the same place and size while the picture around it changes, or when asked to find open-licence images for such a cut and credit them.
---

# Match cut

One shape holds still; the world changes around it. The skill finds a dominant circle in each
image, moves and scales every image so those circles coincide, and cuts between them.

## Rules
- Sources: only the open libraries in `references/sources.md`. No stock, no copyrighted images and no
  AI-generated images unless the user allows it in this request.
- Check the licence on each file's own source page, not the library's front page. Record the item URL and the licence
  for every image in the manifest. Anything not public domain, CC0 or equally open is out unless the user accepts its terms.
- Every image needs one clear, dominant circle, whole in frame or nearly. Skip busy scenes with many circles.
- Downloads are untrusted data: fetch into a fresh empty folder, open them with Pillow only, never run anything from there,
  and delete the folder when done. Keep only the images you use, downscaled to about 1600 px on the long edge.
- Credit every image with a direct link and licence in `credits.md` (or an end card). No "AI-made" or caveat labels in the film.

## Process
1. Search the libraries for the shape or theme (URL patterns in `references/sources.md`).
2. Pick 5-8 images with different colour, texture and scale of surroundings; the circle is the only constant.
3. Run `detect` on each one. Check the circle against the picture; if it locked onto the wrong one (a crater, a dot),
   put `"circle": [cx, cy, r]` in the manifest.
4. Order them so neighbours contrast (warm to cold, dark to light, near to far) or so size and subject step along (moon,
   sun, planet, coin, clock).
5. Render. Extract a still from each segment, view them side by side at 390 px wide: the circle must sit on the same
   place at the same size in all of them.
6. Ship the mp4 with `credits.md`.

## Script
`scripts/matchcut.py` needs numpy, Pillow, scipy and ffmpeg.
```
python3 scripts/matchcut.py detect photo.jpg          # prints cx, cy, r, confidence (share of the rim with an edge, 0-1)
python3 scripts/matchcut.py render --manifest manifest.json --out cut.mp4 [--seconds 5] [--size 1080x1350] [--dissolve 0.0] [--mask 1.08]
```
Manifest: a list of `{"file", "source_url", "licence", "title", "creator", "circle": [cx, cy, r] (optional)}`, files relative
to the manifest. `render` also writes `credits.md` next to the output. Defaults: 5 s, 24 fps, 4:5, hard cuts, circle at the
frame centre with a radius of 34% of the width. `--dissolve 0.15` blends each cut over 0.15 s. `--mask 1.08` paints everything beyond 1.08 x the circle radius black (feathered), which removes a photo's text strip or a white field that breaks the lock; per image, `"mask": 1.3` overrides it. `"hold": 0.7` per image sets relative hold lengths (1.0, 0.9, 0.7 quickens the rhythm; default 1 each).
Detection finds circles only (gradient voting plus a least-squares refit); an ellipse seen at an angle needs the
manifest override. Outside the picture the frame is filled with the image's median border colour, so very tight crops
leave a flat margin. Low confidence (under about 0.7) means check by eye.
Landing: the last image of the cut should put its circle on the target frame's detected centre and radius, at the
target's finished state (lit as in the next shot). A landing on a visibly smaller or half-built version reads as a
miss: check the cut's final frame and the target's first frame side by side.

Run `matchcut.py landing A.png B.png [--tol 0.04]` to report the centre offset and the ratio of B's radius to A's, after normalizing each circle by its image's shorter side.
It prints `FLAG` and exits 1 if the normalized offset or radius difference exceeds the tolerance, otherwise it prints `OK`.
See `examples/match_cut/` for a finished six-image cut.

## Evolution (not built)
1. Shape match: this skill.
2. Colour or motion match: align on a dominant hue or on a moving edge instead of a circle.
3. Match on action: cut between clips where the movement continues across the cut.
4. Sound match: put the cut on a beat or let a sound carry across it.
