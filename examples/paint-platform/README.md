# paint_platform: a 5 s shot whose art is painted by code

The platform scene from `python3 -m filmkit image paint-scene platform` comes out as three RGBA layers (`far` opaque, `mid`, `fg`).
This shot stacks them as parallax depth layers (depths .75 / .88 / 1: the layers overlap, so wide depth gaps would ghost the shared floor and wall) under a slow push and pan, with haze, soft motes, light shafts and the
kit's warm grade and vignette. No art is committed; rebuild it, then render:

```bash
python3 examples/paint-platform/make_layers.py                     # about 20 s CPU, writes assets/ (gitignored)
export PW=/path/to/node_modules/playwright
bash filmkit/canvas/render.sh examples/paint-platform out.mp4 3
node filmkit/canvas/render.js --project examples/paint-platform --sheet sheet.jpg --times 0,1,2,3,4,4.9
```
