# Pending doc text from builder B (for docs/CANVAS.md, INDEX.md, CHANGELOG.md)

## CANVAS.md: line budget rows (helpers, opt-in)
| helper | job | lines |
|---|---|---|
| `filmkit/helpers/flight.js` | `bird` (cycle along a path), `dust`, `scraps` | 53 |
| `filmkit/helpers/clipfx.js` | `FK.clipfx`: `breathe`, `track`, `flick` on a played clip | 34 |
| `filmkit/helpers/water.js` | `FK.surf`: `ring`, `crown`, `wake`, `floater`, `glints` | 110 |
| `filmkit/helpers/rigid.js` | `FK.rigid(cam, S)`: rigid vehicle as column strips in fitted perspective | 129 |
| `filmkit/helpers/wheel.js` | `FK.cycle` (by time or distance), `FK.spokes`, `FK.warp` | 64 |

## CANVAS.md: API lines (after the `particles` block)
Flight, clipfx, water, rigid, wheel (`filmkit/helpers/{flight,clipfx,water,rigid,wheel}.js`, enable by name in the manifest `"helpers"`; pure in t;
`examples/port_helpers` uses each once):
- `FK.bird(g, id, t, path, {s, fps, phase, bob=3, bank=.6, dir='right', tint, ...FK.sprite options})` -> `{x, y, vx, vy, rot, flip}`:
  a manifest cycle `id` flaps along `path` (`t -> [x, y]` or `[[t, x, y], ...]`, Catmull-Rom), faces its travel direction (manifest cycle
  `"faces": "left"|"right"` says which way the art looks; `dir` when nearly still), banks with vertical speed, bobs.
- `FK.dust(g, x, y, t0, t, {n=9, life=.9, spread=60, r0=8, r1=34, c='rgba(214,196,160,1)', a=.5, seed, up=30})` soft puff;
  `FK.scraps(g, x, y, t0, t, {n=12, life=2.6, v=260, fall=70, wind=40, size=16, c, edge, seed})` tumbling paper bits. Both draw
  nothing outside `[t0, t0 + life]`. `c` for dust must be `'rgba(r,g,b,1)'`.
- `FK.clipfx.breathe(g, id, P, box, t, {amp=5, hz=.42, ph, ym, k, cw=6})`: an animal breathing inside a generated take. `P` = what `FK.clip`
  returned (needs `P.n`, `P.el`; falls back to `FK.A[id].frames[P.n]`), `box = [x0, y0, x1, y1]` in source-frame px (`y1` = where it rests,
  never moves), `ym` = row of the back (moves most), `k` 0..1 replaces the breathing cycle, a negative `amp` pushes down (an ear flick:
  `k: FK.clipfx.flick(t, t0)`). Columns of the frame are restretched between the fixed top and base, weight 0 at the box sides, so draw it
  over the same `FK.clip` call. `FK.clipfx.flick(t, t0)` -> 0..1 two quick dips; `FK.clipfx.track([[frame, x, y], ...], n)` -> `[x, y]`
  piecewise-linear point track over source frame index (holds the ends; `P.pt(x, y)` puts it on screen).
- `FK.surf` (water plane; x, y in whatever space `g` is in, so draw inside the plate transform): `ring(g, x, y, t0, t, {r0=6, r1=70,
  life=1.6, n=3, gap=.22, lw=2.2, a=1.25, sq=.28, c, d})` light stroke 'screen' + dark stroke 'multiply' 2 px below;
  `crown(g, x, y, t0, t, {s=1, n=8, life=.9, seed, c, e, col=1})` centre column, droplets that go UP then fall (cut 10 sign fix), foot pit;
  `wake(g, path, t, {t0, t1, step=.05, life=1.1, w0=6, w1=46, sq, spread=1.1, a=1.5})` V of fading arms behind a mover, `path(tau)` -> the water
  point under it; `floater(g, id, x, y, t, {s=.3, frame=1, alt=3, wl=50, flip, ph, until, ringT=1.3, ringR=52, a})` a cycle frame clipped at a
  waterline (`wl` = src px below the anchor), bobs, twitches to frame `alt` (must exist), mirrored reflection, sheds rings;
  `glints(g, P, {x, y, w, h}, t, {n=18, seed, size=5, c, a=.8, rate=.8})` twinkling sparkles in a plate rect (image px, `P` from `FK.plate`).
- `R = FK.rigid(cam, S)`: a rigid painted vehicle (train, car, boat) driven along a straight track in true perspective; recipe
  `recipes/rigid-vehicle.md`. The sprite is cut into `step` px columns, each pinned to a 3D line on the vehicle (front face: across the nose;
  side: distance behind it) and redrawn as a strip between its projected anchors; the middle segment repeats for length. Nothing is generated
  per frame, so the nose, lamps and cars cannot change.
  - `cam = {f, cx, cy (horizon row), vpx (vanishing x of the track), rails: [xNear, xFar, y] (the two rails at row y, plate px; the cut 10
    engine wrote `[[xNear, xFar, y]]`), gauge=1.435}`; build `R` once per film (it owns scratch canvases), not inside `draw` every frame;
    the gauge gives the camera height `R.h`; `R.phi` the track angle.
  - `S = {id (manifest image), F0, FC (front-face columns, sprite px), gap: [g1, g2] (car 1 is FC..g1, then g1..g2 repeats), carLen m,
    half (half width m, default 1.3), step=5, hBody=1, hBelt=2 (m: body bottom and belt line above the rail), rows(xs) -> {belt, bb, rail}}`
    (`rows` = sprite rows of the belt line, body bottom and rail at column xs; blend front to side with `FK.rigid.sm(a, b, x)` and
    `FK.rigid.lin([[x, y], ...], x)`).
  - `R.draw(g, sN, {portalS, opening, dark, ramp=5, cars=5, rock(car), grade(s), tint: {c, a}, zoomBlur: {vp, eps, n=6}})`, `g` already in
    plate px (`g.translate(P.x, P.y); g.scale(P.s)`); `sN` = metres of the nose along the track (grows toward the far end); columns with
    `s > portalS` are the inside part: darkened (`dark: true` = rgba(14,10,9,.88), or `[r,g,b,a]`, over `ramp` m) and clipped to the
    `opening` polygon (plate px) while the outside part draws whole; `grade(s)` -> `{mul: [r,g,b,a], add: [r,g,b,a]}` lights each column by
    its position (shade multiplied, sun catch screened, both cut to the vehicle's alpha); `zoomBlur` averages `n` copies of the outside part
    scaled about the vanishing point by up to `1 + eps` (approach is nearly a zoom); `rock(car)` -> vertical bob in metres.
  - `R.proj(X, Y, Z)` -> plate `[x, y]`; `R.C(s)` -> `[X, Z]` of the track centre; `R.frontPt(sN, xs, ys)` -> `[X, Y, Z]` of a front-face sprite pixel
    (headlamps: `proj` it, glow radius `f * k / Z`); `R.frontVisible(sN)`.
  - What the film passes in (cut 10 train as the example; all measured on the plate and the 1360 x 974 sprite): `cam = {f: 1650, cx: 768,
    cy: 460, vpx: 1606, rails: [420, 100, 855]}`, `S = {id: 'q3_train_front', F0: 30, FC: 505, gap: [838, 1118], carLen: 12,
    rows: xs => { const k = sm(460, 540, xs); return {belt: 575 + (579 + .036 * (xs - 510) - 575) * k, bb: 765 + (751 - .0973 * (xs - 510) - 765) * k,
    rail: 952 + (lin([[505, 905], [570, 906], [720, 858], [900, 805], [1020, 780], [1140, 752], [1260, 740], [1360, 724]], xs) - 952) * k}; }}`;
    `portalS = (f * R.h / (530 - cy) - R.C(0)[1]) / Math.cos(R.phi)` (530 = row where the ground meets the tunnel mouth), the opening polygon,
    the grade and the lamp points (sprite px `[212, 222, 1.25], [85, 640, 1], [350, 640, 1]`) stay in the film's shot file. The columns
    are the part that takes a measuring session: front-face edges, car gaps, three rows per column.
- `FK.cycle(g, id, t, x, y, {fps, phase, dist, stride, face, ...FK.sprite options})` -> frame index: a manifest cycle by time
  (`floor(t * fps + phase)`) or by distance (`dist` px travelled, `stride` px per full cycle, default manifest `stride`: planted feet);
  `face: 'left'|'right'` flips when the art faces the other way (manifest `"faces"`).
  `FK.spokes(g, id, t, x, y, {s, flip, rot, rps=2, n=12, fps=24, color, lw})`: procedural spokes over the wheels `[[cx, cy, r], ...]` (sprite px)
  of the cycle's manifest entry (`"wheels"`), angle stepped on twos.
  `FK.warp(g, id, x, y, t, {s, rot, flip, axis='y', pin='max', n=28, amp=8, speed=.5, len=.8, pow=1.6, bias, src, dry})` -> `{at(ix, iy)}`:
  an image drawn in strips shifted by a travelling sine (wind on a reed or cap), pinned at one edge; `at` gives the layer position of an
  image pixel after the warp so a rider stays on the plant.

## INDEX.md rows
| a bird along a path, dust, thrown paper | helper `flight` (`FK.bird`, `FK.dust`, `FK.scraps`) |
| an animal breathing or an ear flicking inside a video clip; a point tracked on a clip | helper `clipfx` (`FK.clipfx.*`) |
| water plane: rings, splash crown, wake, a bird floating, glints | helper `water` (`FK.surf.*`) |
| a train, car or boat as rigid code in fitted perspective | helper `rigid` (`FK.rigid`), `recipes/rigid-vehicle.md` |
| wheel spokes, a cycle driven by distance, wind on a plant | helper `wheel` (`FK.spokes`, `FK.cycle`, `FK.warp`) |
(and "helpers": [...] list in the footer: add `flight`, `clipfx`, `water`, `rigid`, `wheel`)

## CHANGELOG.md entry
- Helpers `flight`, `clipfx`, `water`, `rigid`, `wheel` ported from the cut 10 engine (`work/engine/lib`): generic only, film data passed in.
  `examples/port_helpers` + `tests/test_port_helpers.py`. Needs `P.n` and `P.el` on the `FK.clip` result for `FK.clipfx.breathe`.

## Porting table: engine `L.*` -> film-kit
Source: `ghibli-fable2-cut10/work/engine/lib/*.js`, `engine.js`. Differences everywhere: assets are `FK.A[id]` / `FK.need(id)` (no `L.img`/`L.cyc`);
the logical canvas is the timeline `w x h` (no hard-coded 1920 x 1080); `L.scale` is `FK.scale`.
| engine | film-kit |
|---|---|
| `L.A`, `L.TL`, `L.shot`, `L.scale` | `FK.A`, `FK.TL`, `FK.shot`, `FK.scale` |
| `L.clamp lerp ease keys hash noise rand spline prog onTwos` | same names in core (`FK.*`). `ease.anticipate`, `L.e(name, t)`, `L.lerpLog` are not in core: write `a * Math.pow(b / a, t)` inline |
| `L.cue(name)` | `FK.at(name)` |
| `L.img(id)`, `L.cyc(id)` | `FK.need(id)` (`.el` for an image, `.frames` for a cycle or clip) |
| `L.sprite`, `L.shadow`, `L.tinted`, `L.grade`, `L.vignette`, `L.blurred` | `FK.sprite`, `FK.shadow`, `FK.tinted`, `FK.grade`, `FK.vignette`, `FK.blurred`; sprite option `rim` and `blur` are not in `FK.sprite` (`blur`: wrap in `FK.blurred`) |
| `L.place(g, x, y, o)` | not exported; three lines (`translate`, `rotate`, `scale`) |
| `L.rimmed(key, el, lx, ly, k, c)` | not ported: generic, but only useful behind a `rim` option in `FK.sprite` (core change request, see report) |
| `L.camera`, `L.plate`, `L.water` | `FK.camera`, `FK.plate` (blur copies via manifest `"blur"`, no `L.blurPick`), `FK.water` |
| `L.blurPick` | internal to `FK.plate` |
| `L.glints` | `FK.surf.glints` |
| `L.cycle` | `FK.cycle` (helper `wheel`; adds `dist`/`stride`) |
| `L.spokes` | `FK.spokes` (helper `wheel`) |
| `L.warp` | `FK.warp` (helper `wheel`) |
| `L.bird`, `L.dust`, `L.scraps` | `FK.bird`, `FK.dust`, `FK.scraps` (helper `flight`) |
| `L.motes` | `FK.motes` (helper `particles`; different look: plain discs, not the soft gradient dot) |
| `L.splash.ring / crown / wake / floater` | `FK.surf.ring / crown / wake / floater` (helper `water`); `FK.splash` in `particles` is the older small version |
| `L.clip.frame` | `FK.clip` (core; `rate` default = clip fps, `from`, `zoom`) |
| `L.clip.n(id, t, o)` with `o.map` | `FK.clipN(id, t, o)` (core, with `o.map`) and `P.n` of `FK.clip` |
| `L.clip.lock` | `FK.lock` / `render.js --lock` (core) |
| `L.clip.breathe / flick / track` | `FK.clipfx.breathe / flick / track`; `breathe` box is in source-frame px, not 1920 x 1080 |
| `L.clip.plate` (brass engraving) | film-specific: keep in the film's `lib/` |
| `L.train3d.make(cam)`, `.draw`, `.proj`, `.C`, `.frontPt`, `.frontVisible` | `FK.rigid(cam, S)`, `R.draw`, `R.proj`, `R.C`, `R.frontPt`, `R.frontVisible` (helper `rigid`) |
| `L.train3d.SP` (sprite measurements) | the film's `S` (see "What the film passes in") |
| `L.train3d` `lamps` | film-specific glow: `R.frontPt` + `R.proj` + a radial gradient in the film's lib |
| `L.rig.part`, `L.rig.breath`, `L.rig.blink`, `L.rig.life`, `L.rig.lid` | `FK.rig.part` (single pivot; the multi-polygon cutout puppet is film-specific), `breath`, `blink`, `life`, `lid` |
| `L.rig.nod`, `L.rig.flick`, `L.rig.crank` | not ported (a few lines of `FK.hash` / `FK.onTwos` in the film; flick curve = `FK.clipfx.flick` shape differs) |
| `L.rig.cat`, `L.rig.eyeSync`, `L.rig.eyeKeep` | film-specific (hard-coded cap polygons and eye boxes): keep in the film's `lib/` |
| `L.mC_skin ink stroke patch tear` | `FK.face.skin ink stroke patch tear` (helper `face`) |
| `L.mC_wet`, `L.mC_girlSad`, `L.mC_boySad` | film-specific (per-sprite feature coordinates) |
| `L.shade.form`, `L.shade.ground`, `L.shade.post`, `L.shade.cfg` | `FK.formShade`, `FK.dapple`, `FK.haze` + `FK.shafts`; `cfg` and the `CHAR` sprite-name regex are film-specific |
| `L.paperbird` (`id`, `fold`) | `FK.bakeCycle` + `FK.fold` (helper `fold`); the seal canvas and wing table stay in the film |
| `Rail.make` (lib/rail.js) | `FK.rail` (helper `rail`) |
