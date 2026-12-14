# Cloud Lab skies (WebGL volumetric clouds)

[Cloud Lab](https://github.com/lovisdotio/cloud-lab) (@OdinLovis, live demo https://cloud-lab-lovis.vercel.app/) is a WebGL 2 volumetric cloud renderer: 8 cloud families x 7 lighting rigs, seedable, deterministic in time. The repo has **no licence file**, so FilmKit never vendors it: clone it outside the repo and point `CLOUDLAB` at the clone.

```
git clone --depth 1 https://github.com/lovisdotio/cloud-lab.git /somewhere/cloud-lab
export CLOUDLAB=/somewhere/cloud-lab PW=<playwright path>
node examples/whale_cloud/render.js out.mp4 --workers 8          # 1920x1080, 24 fps, 10 s
node examples/whale_cloud/render.js --stills 1.3,4.5,7 --dir out --w 1280 --h 720 [--report 1]   # fast look loop
node examples/whale_cloud/render.js --serve                      # prints a URL: the same scene as a live page
```

Live page (`/?live=1`, smooth on a GPU browser; `--views` runs it headless): drag to orbit, wheel to zoom, right-drag or the sliders to move the sun, the `section` slider cuts open the volume (engine `pass: 2`), `time` scrubs the 10 s breach. `--views views.json --dir out` renders such views headless (`[{"yaw":.5,"zoom":.45,"sunB":120,"sunE":30,"slice":.5,"t":4.5}]`, yaw and pitch are offsets in radians from the home camera, `zoom` scales its distance). The film camera swings about the whale and returns to the home view at the pause (t=3.5); `?orbit=0` pins it to the home camera for the old framing.

How: `examples/whale_cloud/` serves the clone at `/cloudlab/` and the vendored three.js at `/three/`. The sky is `createCloudRenderer(canvas).draw(scene, camera, t, {accumulate:false})` on an offscreen WebGL2 canvas (film: `--spp N` averages N samples per frame; 1 leaves the engine's dither visible at 1:1, 3 reduces it but a 1:1 crop still shows some, the first with `accumulate:false` so no history crosses frames; live page: `accumulate:true`, which converges while the view holds still) (headless Chrome, `--use-angle=swiftshader`, no GPU). A three.js layer (transparent canvas, same camera) draws a lit 3D mesh over it, and 2D canvas draws the sun disc and spray. Time is a pure function of `t`, so frames split across workers like any FilmKit shot and ffmpeg encodes the JPEGs. Frames land in `frames_tmp` beside the output: delete it after encoding.

Recipe for a hero object in front of a Cloud Lab sky:
- Pin the sun on screen with the engine's own emitter maths (`plane = 2 tan(fov/2)`, then `x`, `y`, `depth` from the camera basis). Start from the home camera and override `pitch` (a different `orbit()` pitch moves the camera into the clouds), then move its position for framing (see crisp clouds below).
- Build the object in the home camera's space (`to3(px, py, z)` maps screen pixels to it). To let the camera move, express each engine camera in that frame (position and basis `r,u,f` to `(v.r, v.u, -v.f)`; the engine is left-handed, so z flips) and hand it to the three.js camera; the film then swings about the object and the live page is the same code. Light it with a shader that has a fresnel rim from the sun direction (in view space, recomputed per camera), cloud-bounce ambient and a fade into the cloud deck by world height (screen row only when the camera is pinned).
- Crisp clouds come from composition and haze, not samples: a camera skimming the tops fills the frame with near, blurred masses. Raise and pull the camera back (here +1.3 km, -1.5 km, level), `haze: .5`, `erosion: 1.9`, default flow. Then put the deck row the object breaks through at the deck's world height (`deck` km) seen from the camera, not at a guessed screen row.
- Volume on a backlit object: hemisphere light from this frame's sky (top rows) and cloud bounce (bottom rows) sampled off the sky canvas, a broad backlight that reaches in from the silhouette plus a hot edge line (strongest on the edges facing the sun), translucency on thin fins, a fresnel sky/cloud reflection and a sun glint, then a soft shoulder so the rim never clips flat.
- Cloud puffs, splash and wake as instanced billboards over a baked density atlas (many small lobes + fbm), lit per pixel: peach tops, mauve undersides, a silver lining when backlit, and erosion (rising threshold) instead of a fade as they die. Rings of churn sit on a level ring in the scene (half as deep as wide), so they keep a true perspective from every view. Flat canvas sprites read as 2D cut-outs.
- Skin that is not plastic: per-fragment bump from derivatives of a noise field on the rest position, grooves cut into the mesh itself (ventral pleats), thickness and a root where parts join (fins start inside the body), a hot silhouette line on the sun side.
- Colour spray and cloud puffs by sampling the sky canvas, so they match the grade.
- Gate the pause frame numerically: `window.report()` returns the apex bounding box, its margins and whether the sun lies inside the body box.

Cost is CPU only. Measured 12-13 on a 12-core host with SwiftShader (no GPU): about 1 s per 960x540 sky frame and 12 s per 1080p frame in one process; 10 workers rendered the 240-frame film in about 55 minutes.

Use it when: a shot needs real volumetric light (backlit cumulus, sun through a gap) that painted plates fake badly. Not when: the look is flat paper or gouache.
