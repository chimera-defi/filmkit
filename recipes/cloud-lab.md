# Cloud Lab skies (WebGL volumetric clouds)

[Cloud Lab](https://github.com/lovisdotio/cloud-lab) (@OdinLovis, live demo https://cloud-lab-lovis.vercel.app/) is a WebGL 2 volumetric cloud renderer: 8 cloud families x 7 lighting rigs, seedable, deterministic in time. The repo has **no licence file**, so FilmKit never vendors it: clone it outside the repo and point `CLOUDLAB` at the clone.

```
git clone --depth 1 https://github.com/lovisdotio/cloud-lab.git /somewhere/cloud-lab
CLOUDLAB=/somewhere/cloud-lab PW=<playwright path> node examples/whale_cloud/render.js out.mp4 24
```

How: `examples/whale_cloud/` serves the clone at `/cloudlab/`, draws the sky with `createCloudRenderer(...).draw(scene, camera, t, {accumulate:false})` on an offscreen WebGL canvas (headless Chrome with `--use-angle=swiftshader`, no GPU needed), composites 2D shapes on top in the same tick, and pipes JPEG frames into ffmpeg. Time is a pure function of `t`, so frames can be re-rendered or split across workers like any FilmKit shot. Cost is CPU time only: about the demo's `render.js` header.

Use it when: a shot needs real volumetric light (backlit cumulus, sun through a gap) that painted plates fake badly. Not when: the look is flat paper or gouache.
