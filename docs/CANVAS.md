# filmkit canvas: deterministic 2D compositor (design, frozen API)

Extracted from the cut 9 film engine (`ghibli-claude-engine`, `work/engine`): only the generic parts. No film art, no
shot-name tables, no sprite-name regexes (stamp engraving and per-shot configs stay in the film). The film-only helpers
were later ported as generic modules: form shade, haze, shafts, dapple, rail, fold, face strokes, blurred plates. Frames are a pure function of
time: no `Math.random`, `Date`, `performance.now` or state carried between frames, so any frame renders alone and
parallel chunks join seamlessly.

## Line budget (non-blank lines, <= 120 chars; core JS 477, helpers 807 across 11 opt-in files)
Core = what every film loads (`page.html`). Helpers are opt-in: list them in the manifest, `"helpers": ["look", "rail"]`,
and `engine.js` loads `/filmkit/helpers/<name>.js` (names match `^[a-z]+$`) in order, before any shot script.
| core file | job | lines |
|---|---|---|
| `filmkit/canvas/core.js` | pure maths, no DOM: ease, keys, prog, hash, rand, noise, spline, onTwos, lerpLog, camera matrix, timeline (`shotAt`, `cue`, `endFade`). Loads in Node (`module.exports`) and the page (`window.FK`) | 95 |
| `filmkit/canvas/engine.js` | page side: load timeline + manifest + helpers + shot scripts, assets, `shot()` registry, `renderT`, cuts/fades/dissolves, built-in `src` and `clip` shots, camera layers, plate (+ pre-blurred copies), sprite (tint, contact shadow), clip layer, grade, vignette, `jpeg`, `sheet` | 199 |
| `filmkit/canvas/fx.js` | water ripple (row strips), `blurred` (offscreen group blur), `castShadow` (alpha silhouette) | 38 |
| `filmkit/rig/rig.js` | breath, blink, sway, life (combo), lid overlay, part (cutout about a pivot), walk, strips | 52 |
| `filmkit/canvas/render.js` | Node + Playwright: static server, clip and plate-blur pre-extraction, `--still`, `--sheet`, `--out` chunk | 93 |
| `filmkit/canvas/page.html` | canvas + core script tags | 3 |
| `filmkit/canvas/render.sh` | parallel chunks (default 3 jobs), ffmpeg concat, frame-count check | 18 |

| helper (opt-in) | job | lines |
|---|---|---|
| `filmkit/helpers/particles.js` | `petals`, `motes`, `splash` | 68 |
| `filmkit/helpers/look.js` | `LIGHT` presets, `formShade`, `haze`, `shafts`, `dapple` | 79 |
| `filmkit/helpers/rail.js` | `rail(pts)`: arc-length polyline, `at/dAt/yAt/place`; loads in Node too | 31 |
| `filmkit/helpers/fold.js` | `bakeCycle` (derived cycle with a baked decal), `fold` (card -> cycle sprite) | 56 |
| `filmkit/helpers/face.js` | `FK.face`: `skin`, `ink` (sampled, cached), `stroke`, `patch`, `brow`, `mouth`, `tear` | 70 |
| `filmkit/helpers/flight.js` | `bird` (cycle along a path), `dust`, `scraps` | 53 |
| `filmkit/helpers/clipfx.js` | `FK.clipfx`: `breathe`, `track`, `flick` on a played clip | 31 |
| `filmkit/helpers/water.js` | `FK.surf`: `ring`, `crown`, `wake`, `floater`, `glints` | 110 |
| `filmkit/helpers/rigid.js` | `FK.rigid(cam, S)`: rigid vehicle as column strips in fitted perspective | 123 |
| `filmkit/helpers/wheel.js` | `FK.cycle` (by time or distance), `FK.spokes`, `FK.warp` | 64 |
| `filmkit/helpers/puppet.js` | `FK.puppet`: multi-polygon cutout `part`, `nod`, `breath`, `flick`, `crank`, `blink`, `life`, `lid` | 122 |
| `filmkit/helpers/particles.js` | `petals`, `motes` (`soft`), `splash` (one burst), `dust`, `scraps`, `glints` | 109 |
| `filmkit/helpers/look.js` | `LIGHT` presets, `formShade`, `haze`, `shafts`, `dapple` | 76 |
| `filmkit/helpers/rail.js` | `rail(pts)`: arc-length polyline, `at/dAt/yAt/place`; loads in Node too | 31 |
| `filmkit/helpers/fold.js` | `bakeCycle` (derived cycle with a baked decal), `fold` (card -> cycle sprite) | 57 |
| `filmkit/helpers/face.js` | `FK.face`: `skin`, `ink` (sampled, cached), `stroke`, `patch`, `brow`, `mouth`, `tear` | 90 |
| `filmkit/helpers/clipfx.js` | `FK.clipfx.frame`: a generated take as a layer with code-owned timing (`rate: 0`, `map`), crop, zoom; `--lock` | 66 |
| `filmkit/helpers/splash.js` | `FK.splashes`: `crown`, `floater`, `ring`, `wake` for water hits | 95 |
| `filmkit/helpers/vehicle.js` | `FK.vehicle`: a rigid train drawn in fitted perspective along a measured track (`recipes/rigid-vehicle.md`) | 185 |
| `filmkit/helpers/birds.js` | `FK.bird` and flock arcs with flap, scaled by depth | 38 |
| `filmkit/helpers/wind.js` | `FK.warp`: wind sway for foreground plants | 27 |

## Project layout (what a film provides)
```
myfilm/timeline.json   the same schema filmkit.timeline validates (fps, w, h, duration, shots, cues, end_fade)
myfilm/manifest.json   {"images": {id: {file, fx, fy, blur?: [8, 24]}}, "cycles": {id: {frames: [...], fps}}, "clips": {id: {file, fps, from?, to?, vf?}}, "helpers": [...], "libs": [...]}
myfilm/shots/<id>.js   FK.shot({id, assets: [...], draw(g, t, u, FK) {...}})   (only for shots with "draw")
```
A shot is one of: `draw: "shots/x.js"` (code), `src: "plate.png"` + optional `move: [z0,z1,cx0,cy0,cx1,cy1]`
(built-in: cover-fit still, smoothstep zoom/pan, same meaning as `filmkit/cut/camera.py`), or `clip: "take.mp4"`
(built-in: full-frame clip). Transitions: `in: {type: cut|fade|dissolve, dur}`; `end_fade: {start, dur}`.
Shots must draw correctly until `end + 0.7 s` (dissolve overlap).

## API (frozen; shot writers use only this)
Time and maths (`core.js`, also in Node):
- `FK.clamp(x, lo=0, hi=1)`, `FK.lerp(a, b, t)`, `FK.ease.{linear,in,out,inOut,in3,out3,inOut3,outBack}`,
  `FK.prog(t, t0, t1, ease='linear')` eased 0..1 progress, `FK.onTwos(t, fps=12)`.
- `FK.keys(track, t)`: `[[time, value, easeOfSegment?], ...]`, value = number | array | object of numbers; holds ends.
- `FK.hash(i, seed)` 0..1, `FK.rand(seed)` -> 0..1 stream fn, `FK.noise(x, y=0, seed=0)` smooth -1..1,
  `FK.spline([[t,x,y],...], t)` Catmull-Rom -> [x, y].
- `FK.camMatrix({x=960,y=540,zoom=1,rot=0,shake=0,seed=1,t=0}, depth, {dx,dy}={}, W=1920, H=1080)` -> `[a,b,c,d,e,f]`;
  `FK.apply(m, x, y)` -> [sx, sy]. depth 1 = world plane (full move and zoom), 0 = infinitely far (no move);
  zoom seen by a layer = 1 + (zoom - 1) * depth; shake = deterministic noise scaled by depth.
  Parallax rule of thumb: far : mid : near speeds 1 : 2 : 4 (e.g. depths .25, .5, 1).
- `FK.shotAt(TL, T)` -> `{i, shot, t, u, prev, mix}`: active shot, shot-local t, u = t / length; during a dissolve
  `prev` is the outgoing shot and `mix` 0..1 the incoming alpha; `FK.fadeAlpha(TL, T)` black overlay 0..1 (first-shot
  fade-in and `end_fade`); `FK.cue(TL, name, shotId?)` absolute or shot-local seconds; throws on an unknown cue or shot. Only the first shot's
  `in: fade` fades from black; later shots use `cut` or `dissolve`.

Page (`engine.js`, `fx.js`, `rig.js`), all inside `draw(g, t, u, FK)`; logical canvas is timeline `w x h`
(default 1920x1080), `FK.scale` = pixel density of this render:
- `FK.at(name)` -> shot-local seconds of a timeline cue (never hard-code cue times).
- `cam = FK.camera(g, camOpts)`; `cam.layer(depth, g => {...}, {dx, dy})`; `cam.toScreen(depth, x, y)`.
- `P = FK.plate(g, id, {cover=1, fx=.5, fy=.5, dx, dy, blur=0})` cover-fit image (`blur` in image px, needs manifest
  `"blur": [8, 24]`: crossfades the two nearest pre-blurred copies, throws if the plate has none; `P.el` stays the
  sharp image, so skip `FK.water` on a blurred plate); `P.pt(px, py)` -> layer coords of an
  image pixel (glue things onto the plate under any camera move).
- `FK.sprite(g, id, x, y, {s | sx,sy, rot, flip, a, op, frame, fx,fy | ax,ay, tint: {c, a, mode}, shadow: {w, h, a}})`
  anchor default = manifest `fx, fy` (else bottom centre); tint is cached per (id, frame, colour, a, mode) and never
  veils transparent pixels; `shadow` = soft multiply ellipse under the anchor (contact shadow).
  More sprite options (cut 11): `rim: {c, a, k}` a light rim on the alpha edge facing the light, `blur` px (offscreen, cached),
  `form: FK.LIGHT.day` (helper `look`) a form shadow, passed through by every helper that draws sprites (`FK.bird`, `FK.cycle`).
  `FK.place(g, x, y, o)` applies the same translate / rotate / flip / scale a sprite gets (for your own drawing on top).
- `FK.shadow(g, x, y, w, h, {a=.4, c='#2b2a55'})`.
- `FK.castShadow(g, id, x, y, {s, rot, flip, frame, squash=.3, skew=0, blur=4, a=.45, c})` (`fx.js`): a shadow with the sprite's own alpha
  silhouette (a maple leaf throws lobes), flattened onto the ground, sheared by `skew`, blurred, multiplied. (x, y) = where the anchor touches
  the ground. Do not use `ctx.filter` on a small shape for this: it drew nothing in the compositor; `FK.blurred` is the safe route.
- `FK.clip(g, id, t, {rate (source frames per second, default clip fps), from=0, zoom=1, fx=.5, fy=.5, a=1})` -> P:
  draws manifest clip `id` (pre-extracted to JPEG frames by `render.js`) cover-fit; frame = from + floor(t * rate),
  held at the last frame. A generated mp4 is a layer like any plate: draw sprites and particles over it.
  `o.map(n)` remaps the frame (hold or skip a bad stretch), `o.dx, o.dy` shift after the edge clamp; the result also has `n` (source frame
  shown) and `el` (its image). `FK.clipN(id, t, o)` gives `n` without drawing. Manifest clip `"vf": "<ffmpeg filter>"` (e.g. lanczos
  upscale + unsharp) runs at extraction and is part of the cache stamp. `render.js --lock` sets `FK.lock`: `FK.camera` becomes the identity
  and `FK.clip` ignores zoom and offsets, for evidence stills of motion inside a take.
- Manifest `"libs": ["lib/x.js"]`: film-local scripts (relative, no `..`), loaded in order after helpers and before shot scripts;
  the place for code every shot of one film shares (expose it on one global, e.g. `window.FILM`).
- `FK.grade(g, [{mode: 'multiply'|'soft-light'|'screen'|'overlay', c, a}])`, `FK.vignette(g, a=.35, size=.55)`
  (call outside camera layers).
- `FK.water(g, P, {x, y, w, h} (image px), t, {amp=2, rowH=3, speed=.4, freq=.09})` shimmer: horizontal strips of
  the plate region shifted by travelling sines (drawImage strips, never getImageData).
- Helper `particles` (`filmkit/helpers/particles.js`, manifest `"helpers": ["particles"]`):
  `FK.petals(g, t, {n=24, seed, rect: [x,y,w,h], fall=60, wind=40, size=[6,12], c=['#f6c9d6','#fff0f4'], a=.9})`
  tumbling petals that wrap inside rect; `FK.motes(g, t, {n, seed, rect, vx, vy, size, c, a})` lighter-blend motes;
  `{soft: true}` draws the cut 10 look instead: glowing gradient dots that wander.
- `FK.splash(g, x, y, t0, t, {r=60, squash=.28, rings=2, drops=10, life=1.1, c='#eaf6ff', seed})` ring(s) on water
  plus a droplet crown; draws nothing outside [t0, t0 + life].
- Rig (`rig.js`, pure in t): `FK.rig.breath(t, {hz=.38, amp=.007, ph})` scale delta; `FK.rig.blink(t, {seed, every=4,
  dur=.2, first})` 0..1 (1 closed); `FK.rig.sway(t, {hz=.25, amp=1, seed})` -1..1 slow noise sway;
  `FK.rig.life(t, {seed})` -> {chest, headDy, headRot, sway, blink}; `FK.rig.lid(g, {x, y, rx, ry, k, skin, ink, rot})`
  eyelid overlay; `FK.rig.part(g, id, pivot: [px, py], rot, fn?)` draw a sprite rotated about a pivot (cutout limb,
  keep |rot| < 0.09 rad).

Look, rail, fold, face (`filmkit/helpers/{look,rail,fold,face}.js`, each enabled by its name in the manifest `"helpers"` list; every one pure in its arguments):
- `FK.LIGHT = {day, dusk}`: `{light: [lx, ly] (toward the light), c, a, k (shadow px at scale 1)}`, plain data; pass your own.
- `FK.formShade(g, id, x, y, spriteOpts, light = FK.LIGHT.day)`: `FK.sprite` then a multiply form shadow clipped to the
  sprite's alpha (cached per id, frame, light, k). Follows `flip`, `rot`, scale; skips `op` and near-zero `a`. Returns
  the sprite's `{ax, ay, w, h}`. Which sprites get it is the caller's choice (no name tables).
- `FK.haze(g, {y, h, c, a, t?})` screen band around y (pass `t` to breathe); `FK.shafts(g, t, {n=2, seed, angle=.5,
  c, a, rect})` faint diagonal light shafts; `FK.dapple(g, t, [x, y, w, h], {seed, a, c, sz})` drifting blotch shade
  (`g.clip` a polygon first for other shapes).
- `FK.blurred(g, px, fn(ctx))` (`fx.js`): draw a group blurred by `px` layer px through one offscreen; the only live
  `ctx.filter` per frame. (`formShade` also uses one `blur(2px)` filter while it builds a cache entry.)
- `R = FK.rail([[x, y], ...])` -> `{pts, len, at(d) -> [x, y, angle], dAt(x), yAt(x), place(d, half) -> {x, y, a}}`;
  things ride it by arc length, a body's two ends touch the rail; `place` clamps at the ends (keep
  `half <= d <= len - half`). `require('filmkit/helpers/rail.js')` in Node. At a
  tunnel mouth `g.clip` the train to the open side, never draw through the stone.
- `FK.bakeCycle(srcId, newId, fn(ctx, frameIndex, w, h))` -> newId: the source cycle with a decal drawn on every frame,
  built once at the first call (call it inside `draw`, source in the shot's `assets`).
  `FK.fold(g, x, y, u, {src, cycle, k, bs, flip, by, feet, t})`: a flat card (canvas or image) folds shut and `cycle`
  springs out of it, squash and stretch about its feet; `u` 0..1, `t` flaps the cycle at 12 fps once `u >= 1`.
- `FK.face.skin(el, x, y, r)` / `ink(el, x, y, w, h)` sample the art ([r, g, b]; pass a tinted element, e.g.
  `FK.tinted(...)`, and the edit takes the tint); `stroke(g, pts, w, col, a, frac, taper)` tapered pen line,
  `patch(g, pts, col, a)` skin patch with soft rim, `brow(g, x, y, len, {dir, k, w, col, a})`,
  `mouth(g, x, y, w, bend (+ smile, - frown), {w, col, a})`, `tear(g, pts, p, r)`. All in sprite pixels: `translate` to
  the sprite anchor and `scale` first.
- Walk cycle (`rig.js`, recipe `recipes/walk-cycle.md`): `FK.rig.walk(dist, {n, stride, s, bob})` -> `{frame, bob, ph}`; `dist` = world px
  travelled, `stride` = manifest cycle `stride` (sprite px per full cycle, from `filmkit.cut.cells`), so planted feet do not slide;
  `FK.rig.strips(g, id, x, y, {s, frame, x1, dy(u), n})` draws a sprite in vertical strips so the part left of fraction `x1`
  (a tail) shifts in y by `dy(u)`, u = 0 at the root .. 1 at the tip. A cycle is a manifest `cycles` entry: `{frames, fx, fy, stride}`.

Flight, clipfx, water, rigid, wheel, puppet (`filmkit/helpers/*.js`, enabled by name; pure in t; `examples/port_helpers` uses each once).
The header comment of each file is its full reference; the short form:
- `FK.bird(g, id, t, path, {s, fps, phase, bob=3, bank=.6, dir, tint, form, ...sprite opts})` -> `{x, y, vx, vy, rot, flip}`: a manifest
  cycle flaps along `path` (`t -> [x, y]` or `[[t, x, y], ...]`), faces its travel (manifest `"faces"`), banks, bobs.
  `FK.dust(g, x, y, t0, t, o)` soft puff (`c` as `'rgba(r,g,b,1)'`); `FK.scraps(g, x, y, t0, t, o)` tumbling paper bits.
- `FK.clipfx.breathe(g, id, P, box, t, {amp=5, hz=.42, ph, ym, k})`: an animal breathing inside a played take (`P` from `FK.clip`;
  `box = [x0, y0, x1, y1]` in source px, `y1` stays put, `ym` the row that moves most; negative `amp` + `k: FK.clipfx.flick(t, t0)` = an
  ear flick). `FK.clipfx.track([[frame, x, y], ...], n)` -> `[x, y]` point track by source frame (`P.pt` puts it on screen).
- `FK.surf.ring / crown / wake / floater / glints` (water plane, in whatever space `g` is in): expanding rings, a splash crown whose drops go
  up then fall, the V behind a mover, a cycle frame floating at a waterline with a reflection, sparkles in a plate rect.
- `R = FK.rigid(cam, S)` (build once per film): a painted vehicle as sprite columns pinned to 3D lines on a straight track; `R.draw(g, sN,
  {portalS, opening, dark, grade, zoomBlur, rock})`, `R.proj`, `R.C`, `R.frontPt`. Measurements and a worked example:
  `recipes/rigid-vehicle.md` and the header of `rigid.js`.
- `FK.cycle(g, id, t, x, y, {fps, phase, dist, stride, face, ...sprite opts})` -> frame (by time, or by distance for planted feet);
  `FK.spokes(g, id, t, x, y, {rps, n})` over manifest `"wheels"`; `FK.warp(g, id, x, y, t, {...})` -> `{at(ix, iy)}` wind in strips.
- `FK.puppet.part(g, id, x, y, o, parts)`: several polygons cut from one sprite, each redrawn about its own pivot, children riding their
  parent (`of`); keep |rot| under ~0.09 rad. Curves `nod`, `breath`, `flick`, `crank`, `blink`, `life`, `lid` (stepped on twos unless
  `fps` says otherwise). Exact port of the cut 10 engine rig, so cut 10 shots port without a visible change.
## Porting and film-local code
Manifest, load order: `"helpers"` (names `^[a-z]+$`), then `"libs": ["lib/x.js", ...]` (film-local scripts, path under
the project, `^[\w./-]+\.js$`, no `..`; loaded in order), then shot scripts. Libs may use every `FK.*` the
helpers defined.
- `FK.shotNow`: the timeline entry (`{id, start, end, ...}`) of the shot being drawn; set before each `draw`.
- `FK.afterShot(g, shot, tLocal)`: optional hook a film assigns; called after the shot's `draw`, inside its clip/save
  (per-shot grade, vignette). Runs for both sides of a dissolve. Unset by default.
- `FK.plate(..., {free: true})`: no clamp of `fx`/`fy` (default clamps so no image edge shows); an edge may appear.
- `FK.motes(g, t, {soft: true, n=20, seed=1, rect, vx=14, vy=-9, size=[3, 9], c='rgba(255,244,200,1)', a=.7})`: soft
  radial blobs instead of the hard motes.

Helpers loadable by name (`filmkit/helpers/<name>.js`) and the `FK.` names each defines:
| name | defines |
|---|---|
| `look` | `LIGHT`, `formShade`, `haze`, `shafts`, `dapple` |
| `rail` | `rail` |
| `fold` | `bakeCycle`, `fold` |
| `face` | `face.{skin, ink, stroke, patch, brow, mouth, tear, wet}` |
| `particles` | `petals`, `motes` (`soft`), `splash`, `dust`, `scraps`, `glints` |
| `clipfx` | `clipfx.{text, n, frame, breathe, plate, flick, track}` |
| `splash` | `splashes.{ring, crown, wake, floater}` |
| `vehicle` | `vehicle.{SP, make}` |
| `birds` | `cycle`, `spokes`, `bird` |
| `wind` | `warp` |
- `FK.dust(g, x, y, t0, t, {n=9, life=.9, spread=60, r0=8, r1=34, c, a=.5, seed=1, up=30})` puff;
  `FK.scraps(g, x, y, t0, t, {n=12, life=2.6, v=260, fall=70, wind=40, size=16, c, edge, seed})` paper scraps;
  `FK.glints(g, P, r, t, {n=18, seed=1, size=5, c, a=.8, rate=.8})` twinkles in plate rect `r {x, y, w, h}` (plate
  px, `P` from `FK.plate`).
- `FK.cycle(g, id, t, x, y, {fps (cycle fps), phase, face 'left'|'right', ...sprite opts})` plays a manifest cycle
  (`face` flips when it differs from the cycle's `faces`); returns the frame. `FK.spokes(g, id, t, x, y, {rps=2, n=12,
  fps=24, color, lw=1.3, ...placement})` spins spokes at the cycle's `wheels: [[cx, cy, r], ...]`.
  `FK.bird(g, id, t, path, {bob=3, dir, bank=.6, phase, ...})` flies a cycle along `path` (`t => [x, y]` or
  `[[t, x, y], ...]` spline), banks with vertical speed; returns `{x, y, vx, vy, rot, flip}`.
- `FK.warp(g, id, x, y, t, {s, rot, flip, fx, fy | ax, ay, axis='y', pin='max', n=28, amp=8, speed=.5, len=.8, pow=1.6,
  bias=0, src, dry})` draws an image in strips swaying in a travelling wave; returns `{at(ix, iy)}` (layer coords of an
  image pixel after the warp); `dry: true` only answers `at`.
- `FK.splashes` (water plane, pure in t): `ring(g, x, y, t0, t, {r0=6, r1=70, life=1.6, n=3, gap=.22, lw=2.2, a=1.25,
  sq=.28, c, d})` expanding ellipses; `crown(g, x, y, t0, t, {s=1, n=8, life=.9, seed, c, e, col=1})` centre column plus
  droplets; `wake(g, pathFn(tau) -> [x, y], t, {t0, t1, step=.05, life=1.1, w0=6, w1=46, sq, spread=1.1, a=1.5})` V wake
  behind a moving point; `floater(g, id, x, y, t, {s=.3, frame=1, alt=3, wl=50, flip, ph, until, ringT=1.3, ringR=52,
  a=1})` a cycle frame sitting in water with reflection and rings (twitches to frame `alt`).
- `FK.vehicle.make(cam, {sprite='vehicle_front', SP, carLen=12, gauge=1.435, halfWidth=1.3, minZ=.6})` -> `V`: a
  rigid sprite in true perspective on a straight track; `cam = {f, cx, cy, vpx, rails: [[xNear, xFar, y]]}`; `SP` =
  sprite measurements (default `FK.vehicle.SP`, the cut 10 train). `V.draw(g, sNose, {cars=5, step=5, portalS, opening,
  dark, darkC, darkA=.88, darkRamp=5, rock(car), grade(s), tint {c, a}, zoomBlur {vp, eps, n=6}, alpha})` (`g` in plate
  px; `sNose` = nose distance along the track); `V.lamps(g, sNose, a, {size=1, bob, opening, portalS, c})` headlamp
  glows; `V.frontPt(sNose, xs, ys)` -> [X, Y, Z]; `V.frontVisible(sNose)`; `V.proj`.
- `FK.clipfx.frame(g, id, t, {rate=30, from=0, map, zoom=1, fx, fy, dx, dy})` -> `{n, s, x, y, pt}`: draws manifest clip
  `clip_<id>` (list `clip_<id>` in the shot's `assets`; `id` here is without the prefix) cover-fit; source frame =
  `map(clamp(from + floor(t * rate)))`, so `rate: 0` plus `map: t => frame` hands the timing to code (a generated take).
  Negative `rate` plays backwards. Other `clipfx`: `n(id, t, o)` the frame index; `breathe(g, id, P, box, t, {ym, amp=5,
  hz=.42, ph, k})`; `plate(g, P, cx, cy, w, slope, a=.85, tx=-92)` engraved text from `clipfx.text`; `flick(t, t0)`;
  `track(keys, n)` piecewise-linear [x, y] over source frame.

Manifest `"clips": {id: {file, fps, from?, to?, vf?}}`: `from`/`to` (seconds) keep one cut of the take (ffmpeg
`-ss`/`-to`), `vf` is an ffmpeg filter chain run before `fps=<fps>`. Frames go to `.fk_cache/clip_<id>/%05d.jpg` (JPEG `-q:v 2`); the
stamp is size, mtime, fps, from, to and vf, so changing any one rebuilds. Timeline `clip` shots are cached as `s:<id>`
at the timeline fps.
Renderer flags beyond the list in Renderer:
- `--shot ID`: render that shot alone on black; `--t` and `--times` are then shot-local. If ID is not in the timeline,
  `shots/ID.js` is loaded and the shot runs from 0 to 60 s with a cut.
- `--lock`: switches the clip camera move off: `FK.clipfx.frame` forces `zoom 1, fx .5, fy .5` (only `clipfx` reads it).
- `--prep`: extract clips and blur copies, write `.fk_cache/clips.json`, then exit (render.sh runs it once).
- `--sheet OUT --times a,b,c --cols N`: contact sheet of exactly those times (default `--n 6` between `--from`/`--to`),
  3 columns, 480 px cells labelled with the time.
- `--still OUT --t SEC`: one frame at SEC; always JPEG data (`FK.jpeg`, quality `--q`), whatever the extension.

## Gotchas (found building a film from cold)
- Several shots may share one `draw` file that registers all of them with `FK.shot`: the file is loaded once per timeline shot that
  names it (harmless, same registration). Separate shot files cannot share helpers; put shared code in one file or under a `FK.<name>` object
  set by the first-loaded script.
- Plate cover margin: a layer at depth d moves `d x pan` px for a camera pan of `pan` logical px. The plate shows a hard edge unless
  `cover >= 1 + 2 * d * maxPan / W` (zoom-in helps, so this is safe). Pan 190 px at depth .5 on 1280 wide -> cover 1.3.
- Depth above 1 is allowed (foreground branch at 1.6 crosses faster than the world plane); keep such pieces cut with margin.
- The renderer loads every shot script in the timeline, so one missing file stops even a still of another shot: keep a placeholder
  (`FK.shot({id, assets: [], draw(g) {...}})`) for shots not written yet.
- A draw error in a sheet or still can come out as black cells with no message; check one `--still` at full size first.

## Renderer
`node filmkit/canvas/render.js --project DIR (--still out.jpg --t SEC | --sheet out.jpg --from S --to S
--n 6 [--times a,b,c] [--cols 3] | --out chunk.mp4 --from F --to F | --prep (extract clips only)) [--scale 1] [--q .95]`; `filmkit/canvas/render.sh DIR out.mp4
[jobs=3] [scale=1]`. Playwright from `$PW` or `require('playwright')`; browser from `$CHROME`
(else `/usr/bin/google-chrome` if present, else Playwright's own Chromium). Manifest images with `"blur": [8, 24]` get
copies made by ffmpeg `gblur` in `DIR/.fk_cache/blur/<id>_b<s>.jpg` (same stamp and temp-swap as clips; the page reads
the sizes from the manifest, so a missing copy is a load error, not a silent sharp plate). Clips are extracted once to
`DIR/.fk_cache/clip_<id>/%05d.jpg` (rebuilt when the mp4's size, mtime, the fps, `from`, `to` or `vf` change; extracted aside, then swapped
in). render.sh runs `--prep` once, then chunks only read the cache; it fails on any chunk error, a non-zero ffmpeg exit
or a frame-count mismatch.

## Tests
`node --test` (core maths: keys/ease ends, rail arc length, `place` ends on the rail, `dAt`/`yAt` round trip, camera depth 0 vs 1, toScreen inverse, shotAt across cut and
dissolve, cue lookup, fadeAlpha) and `python3 -m unittest discover tests` (also renders the 3 s examples in
`examples/canvas_demo` and `examples/film_helpers` (every helper once, plate blur 0 -> 24) when Playwright resolves: frame count, two separate processes give identical bytes for one
frame, not-black / not-uniform frames, and a 6-frame contact sheet).
