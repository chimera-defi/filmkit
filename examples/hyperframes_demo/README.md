# HyperFrames demo (recipe: [recipes/hyperframes.md](../../recipes/hyperframes.md))
A 6 s title and counter wall in the FilmKit steel-and-cream look, written as one HTML page and rendered by HyperFrames. $0, no media calls.

- `index.html`: the composition. `demo.mp4`: its render. `overlay/index.html`: a transparent lower third for `bin/hf_overlay.sh`.
- Render: `cd` into a project made by `npx hyperframes init`, copy `index.html` over its own, then `npx hyperframes check --json` and `npx hyperframes render --quality looks -o demo.mp4`.
- `ffprobe demo.mp4`: h264, 1920x1080, 30 fps, 6.000 s, about 0.6 MB. `lint` reports 0 errors and 4 style warnings (nested cards).
