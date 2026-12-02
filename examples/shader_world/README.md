# Lantern valley

A 25-line scene reveals a dusk valley as a warm light radius grows from a lantern at frame centre.
The mountains use `erodedFbm`, mist uses `heightFog`, the lake uses `waterWaveD` and
`fresnelDielectric`, and the sky uses `atmosphereSky` from the atmosphere module. Beyond the light is
near black. This is a layered procedural landscape, with no external images or generation cost.

## Make it

Run from the kit root:

```bash
python3 -m filmkit shader fetch
python3 -m filmkit shader bundle examples/shader_world valley \
  erodedFbm heightFog waterWaveD fresnelDielectric atmosphereSky --modules noise volume water atmosphere
export PW=$(PYTHONPATH=. python3 -m filmkit pw)
node filmkit/canvas/render.js --project examples/shader_world \
  --still examples/shader_world/still.jpg --t 4
```

The output is 1080×1350. The kit's headless Chrome renderer uses software GL with `--disable-gpu`.
For half shader resolution, change `res: 1` to `res: 0.5` in `shots/valley.js`; leave the timeline dimensions
unchanged. For a full six-second film:

```bash
bash filmkit/canvas/render.sh examples/shader_world valley.mp4 2
```

`glsl/valley.scene.glsl` is the editable scene; `glsl/valley.glsl` is generated. Only its selected library
functions and dependencies are copied, with the MIT attribution in `glsl/NOTICE.md`. Rebuild after edits.
See [SHADER_SKILLS](../../docs/SHADER_SKILLS.md) for the cache pin and bundling contract.

## Render verification

The scene bundle was generated against the pinned checkout. Still rendering and performance measurement
require a runtime that permits Chrome to launch and the canvas renderer to bind a local HTTP server.
No timing is claimed without a completed render.
