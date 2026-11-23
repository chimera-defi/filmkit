# code_only: an 18 s shot drawn with no image or video

Every pixel comes from code: no art file, no clip, no generation cost. The nine layers of a film-kit shot switch on one at a
time (cue times in `timeline.json`), each with a caption naming the tool that draws it:

| s | layer | tool |
|---|---|---|
| 0 | sky gradient and cloud puffs | `FK.hash`, gradients |
| 2 | two hill ranges at camera depths .15 and .3 | `FK.camera(g, c).layer(depth, fn)`, `FK.noise` |
| 4 | lake with mirrored hills, ripple rings, glints | `FK.surf` (helper `water`) |
| 6 | meadow, grass blades swaying at depth 1 | `FK.noise` per blade |
| 8 | train on a causeway, carriages placed by arc length | `FK.rail(...).place` (helper `rail`) |
| 10 | paper crane on a Catmull-Rom path | `FK.spline` |
| 12 | petals and soft motes | `FK.petals`, `FK.motes({soft})` (helper `particles`) |
| 14 | horizon haze and light shafts | `FK.haze`, `FK.shafts` (helper `look`) |
| 16 | warm grade and vignette | `FK.grade`, `FK.vignette` |

The camera dollies right and pushes in 6 % over the shot, so the depths show as parallax.

```bash
export PW=/path/to/node_modules/playwright
node filmkit/canvas/render.js --project examples/code_only --sheet sheet.jpg --times 1,5,9,13,17
bash filmkit/canvas/render.sh examples/code_only out.mp4 2
```
