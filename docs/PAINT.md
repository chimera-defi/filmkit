# Code painting (v0.5): `filmkit/paint` and `filmkit image`

Technique credit: fofr.ai, "Painting 1990s anime scenes in Python" (2026-11-20). We use the technique only (paint flat, warp through one
metric camera; one sun vector; depth bands with tapered ink; gouache dabs; 35mm finish; crop-audit loop); the code is our own, numpy + Pillow.

- `python3 -m filmkit image paint-scene platform out.png [--seed N] [--layers DIR]` renders the one scene (far / mid / fg RGBA layers, ~25 s CPU at 2048x1152).
- `image finish IN OUT [--seed N] [--strength S]` runs the film finish (halation, corner fringing, tone shoulder, clumped grain, YIQ, tape jitter) on any image.
- `image crop-review IN OUT` writes a sheet: the full frame plus 1:1 crops at the busiest, brightest and darkest regions. Look at it before shipping; `make` writes `review/crops.jpg` from a mid-film frame.
- `image key|gen|edit`: wrappers for `cut.key` and `Gen.image` (`edit` is `image` with the input as the reference; gen.py has no separate edit endpoint).
- Audit loop that caught the flaws: symmetric tunnel (off-axis camera), grid paving (Voronoi), striped noise (square-celled noise only), washed corners (vignette, fog), misaligned shadows (one sun vector).
| `paint.strokes.repaint(guide, labels, mask, radii, seed, angle)` / `image repaint IN OUT [--labels L.png] [--seed N]` | Coarse-to-fine curved brush strokes along the forms (bristle streaks, dry tails, label-confined). Method: Hertzmann 1998. | ~31 s at 2048x1152, one core |
