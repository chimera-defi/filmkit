# Cloud Lab skies (WebGL volumetric clouds)

[Cloud Lab](https://github.com/lovisdotio/cloud-lab) (@OdinLovis, live demo https://cloud-lab-lovis.vercel.app/) is a WebGL 2 volumetric cloud renderer: 8 cloud families x 7 lighting rigs, seedable, deterministic in time. The repo has **no licence file**, so FilmKit never vendors it: clone it outside the repo and point `CLOUDLAB` at the clone.

```
git clone --depth 1 https://github.com/lovisdotio/cloud-lab.git /somewhere/cloud-lab
export CLOUDLAB=/somewhere/cloud-lab PW=<playwright path>
node examples/whale_cloud/render.js out.mp4 --workers 8          # 1920x1080, 24 fps, 10 s
node examples/whale_cloud/render.js --stills 1.3,4.5,7 --dir out --w 1280 --h 720 [--report 1]   # fast look loop
```

How: `examples/whale_cloud/` serves the clone at `/cloudlab/` and the vendored three.js at `/three/`. The sky is `createCloudRenderer(canvas).draw(scene, camera, t, {accumulate:false})` on an offscreen WebGL2 canvas (headless Chrome, `--use-angle=swiftshader`, no GPU). A three.js layer (transparent canvas, same camera) draws a lit 3D mesh over it, and 2D canvas draws the sun disc and spray. Time is a pure function of `t`, so frames split across workers like any FilmKit shot and ffmpeg encodes the JPEGs. Frames land in `frames_tmp` beside the output: delete it after encoding.

Recipe for a hero object in front of a Cloud Lab sky:
- Pin the sun on screen with the engine's own emitter maths (`plane = 2 tan(fov/2)`, then `x`, `y`, `depth` from the camera basis). Keep the home camera height and override only `pitch`; a different `orbit()` pitch moves the camera into the clouds.
- Build the object in camera space (`to3(px, py, z)` maps screen pixels to world) so it sits on the same camera as the sky; light it with a shader that has a fresnel rim from the sun direction, cloud-bounce ambient and a fade into the cloud deck by screen y.
- Colour spray and cloud puffs by sampling the sky canvas, so they match the grade.
- Gate the pause frame numerically: `window.report()` returns the apex bounding box, its margins and whether the sun lies inside the body box.

Cost is CPU only. Measured 12-13 on a 12-core host with SwiftShader (no GPU): about 1 s per 960x540 sky frame and 12 s per 1080p frame in one process; 10 workers rendered the 240-frame film in about 55 minutes.

Use it when: a shot needs real volumetric light (backlit cumulus, sun through a gap) that painted plates fake badly. Not when: the look is flat paper or gouache.
