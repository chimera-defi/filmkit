# Cloud sea (our own WebGL2 volumetric clouds)

`examples/whale_cloud/` renders a sunset cloud sea and a breaching whale with our own raymarcher in three.js r187. The same scene runs as the live page and as the film. [Cloud Lab](https://github.com/lovisdotio/cloud-lab) by Lovis Odin (live demo https://cloud-lab-lovis.vercel.app/) is **only the visual reference**. Its repo has no licence file, so FilmKit does not clone, vendor or hotlink it; it is compared with screenshots of the public demo only.

```
export PW=<playwright path>
node examples/whale_cloud/render.js out.mp4 --workers 2 [--spp 8]   # default budget: 2 workers, nice 10, 90-min timeout; 1920x1080, 24 fps, 14 s
node examples/whale_cloud/render.js --stills 1.2,3.5,7.2 --dir out --w 960 --h 540 [--spp 4] [--report 1]   # fast look loop
node examples/whale_cloud/render.js --serve                          # prints a URL: the live page
```

Files:
- `clouds.js` holds the volume.
- `whale.js` is the procedural humpback (bioluminescence, deck wetness, and spine/fin pose).
- `scene.js` is one world-space scene: camera, sun, timeline, splash, drops, the live loop and the film hooks (`?film=1`, `window.drawAt`, `window.report`).
- `index.html` is the page.

How the volume works:
- **Density.** The deck is a heightfield of cumulus heaps: a union of spherical caps baked to 256² with a 24-unit period, displaced by 3 octaves of inverted-Worley billow from a 64³ texture. The surface ramp is thin (`clamp((h + noise)*7)`), so edges are crisp rather than foggy. The splash is up to 32 stretched lobes inside 2 bound spheres. Noise at the lobes' own scale (radius .3–1) breaks each outline; noise much larger than a lobe leaves cotton balls. Craters at the breach points sink the deck.
- **Light.** A 5-step march toward the sun (3 past 30 units). Beer–Lambert, the powder term, dual-lobe Henyey–Greenstein, and depth-darkened sky ambient (peach tops, mauve valleys).
- **Crispness.** Void-and-cluster blue-noise jitter per pixel, plus R2 sub-pixel jitter. Ping-pong MRT half-float targets accumulate samples. The live page renders at full resolution once still and stops after 48 samples. The film averages `--spp` passes per frame.
- **Empty-space skipping.** Above the deck, steps scale with the height gap. Inside a splash bound, steps use the distance to the nearest lobe. When a coarse step lands in cloud, the march backs up and walks in finely.
- **Whale compositing.** The whale renders to an MSAA target, and a second pass stores 1/distance to the whale. The march snapshots the cloud in front of the whale. The composite is display-space "over": `mix(full, front, whaleAlpha) + T_front * premultipliedWhale`. Cloud therefore hides the whale where it dives, and the whale's colour is not lifted by the tone curve.

Traps (each one cost a render):
- Step exhaustion looks like a hard-edged hole of bare haze. A splash bound stepped at the fine size used up all 160 steps before rays reached the deck behind it. Step by distance to the lobes.
- Fog the front snapshot exactly as the full march is fogged. Otherwise a buried whale shows as an unfogged mauve silhouette.
- With `glslVersion: THREE.GLSL3`, three no longer defines `gl_FragColor`: declare `layout(location=N) out` and use `texture()`. `flat` is a reserved word.
- Adaptive resolution must measure the unclamped frame time on a wall-clock interval. A clamped `dt` with a frame counter never adapts on a slow device. Count any input as moving for 300 ms, so a paused slider drag stays at low resolution instead of flipping to full.
- Don't open a reference engine's source when the job is to build your own (clean room). Reference screenshots are enough.

Live page: one-finger orbit, two-finger pinch, wheel zoom (pointer events, `touch-action: none`). Sun height and direction sliders, play/pause, time scrub, reset. DPR capped at 1.5, and the cloud pass scale steps through [.3 … 1]. The page starts paused when the user prefers reduced motion, and stops when hidden. Without WebGL2 it shows a one-line message.
- **Bank & slice:** a finite cumulus bank/arch above the deck uses coarse-shell skipping, and the `Cut` slider (`0..1`) slices through the cloud volume.
- **Daylight cycle:** `Cycle` advances time of day across dawn, day, sunset, and night (48 s to night, 16 s back to dawn) with stars, aurora, and bioluminescence.
- **Sun & flight controls:** `Sun` mode drags azimuth/elevation on the canvas (releasing on a second pointer for pinch-zoom), alongside `Fly` rail mode, `Cloud cover`, and `Wind`.

Kept from the Cloud Lab era: per-fragment skin bump, ventral pleats, fins rooted inside the body, a hot sun-side rim, and the numeric pause gate (`window.report()`: the apex bounding box and whether the sun lies inside the body).

Cost: CPU only here (SwiftShader, no GPU). See the film run notes in the PR for measured per-frame cost. A phone GPU frame rate has not been measured yet.

Use it when: a shot needs real volumetric light (backlit cumulus, a sea of cloud tops) that painted plates fake badly. Not when: the look is flat paper or gouache.
