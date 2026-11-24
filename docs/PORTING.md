# Porting a shot from the cut 9/10 engine (`L.*`) to film-kit (`FK.*`)

Source: the cut 10 film's own engine (`lib/*.js` and `engine.js`, not in this repo). Cut 11 ported all 13 cut 10 shots with this table and
checked each against the engine still (a cut 11 parity script, now `filmkit.review.same`: mean abs diff <= 3/255, no 240x180 block above 6/255).
Everywhere: assets are `FK.A[id]` / `FK.need(id)` (no `L.img`/`L.cyc`), the logical canvas is the timeline `w x h`, `L.scale`
is `FK.scale`, and film-specific code (cue tables, sprite-name regexes, measured polygons) goes in the film's `lib/` via the
manifest `"libs"`.

| engine | film-kit |
|---|---|
| `L.A`, `L.TL`, `L.shot`, `L.scale` | `FK.A`, `FK.TL`, `FK.shot`, `FK.scale` |
| `L.clamp lerp lerpLog e ease keys hash noise rand spline prog onTwos` | same names in core (`FK.*`), incl. `ease.anticipate` |
| `L.cue(name)` | `FK.at(name)` |
| `L.img(id)`, `L.cyc(id)` | `FK.need(id)` (`.el` for an image, `.frames` for a cycle or clip) |
| `L.place(g, x, y, o)` | `FK.place` |
| `L.sprite` (with `rim`, `blur`), `L.shadow`, `L.tinted`, `L.rimmed`, `L.grade`, `L.vignette`, `L.blurred` | `FK.sprite` (same options), `FK.shadow`, `FK.tinted`, `FK.rimmed`, `FK.grade`, `FK.vignette`, `FK.blurred` |
| `L.camera`, `L.plate`, `L.water`; `L.blurPick` | `FK.camera`, `FK.plate` (blur copies from manifest `"blur"`), `FK.water`; internal to `FK.plate` |
| `L.glints`, `L.splash.ring / crown / wake / floater` | `FK.surf.glints / ring / crown / wake / floater` (helper `water`; `FK.splash` in `particles` is the older small one) |
| `L.cycle`, `L.spokes`, `L.warp` | `FK.cycle` (adds `dist`/`stride`), `FK.spokes`, `FK.warp` (helper `wheel`) |
| `L.bird`, `L.dust`, `L.scraps` | `FK.bird`, `FK.dust`, `FK.scraps` (helper `flight`) |
| `L.motes` | `FK.motes(g, t, {soft: true, ...})` (helper `particles`) |
| `L.clip.frame`, `L.clip.n` with `o.map`, `L.clip.lock` | `FK.clip` (`rate` defaults to the clip's fps: pass the engine's 30 if it relied on that), `FK.clipN` / `P.n`, `FK.lock` (`render.js --lock`) |
| `L.clip.breathe / flick / track` | `FK.clipfx.breathe / flick / track` (`box` in source-frame px) |
| `L.train3d.make(cam)`, `.draw`, `.proj`, `.C`, `.frontPt`, `.frontVisible` | `FK.rigid(cam, S)` and the same methods (helper `rigid`); the sprite measurements `SP` become the film's `S` |
| `L.rig.part` (multi-polygon), `nod`, `breath`, `flick`, `crank`, `blink`, `life`, `lid` | `FK.puppet.*` (helper `puppet`, exact port); `FK.rig.*` is the older single-pivot rig |
| `L.mC_skin ink stroke patch tear` | `FK.face.*` (helper `face`) |
| `L.shade.form`, `L.shade.ground`, `L.shade.post` | `FK.sprite(..., {form: light})` / `FK.formShade`, `FK.dapple`, `FK.haze` + `FK.shafts` (helper `look`) |
| `L.paperbird` (`id`, `fold`) | `FK.bakeCycle` + `FK.fold` (helper `fold`) |
| `Rail.make` | `FK.rail` (helper `rail`) |
| Film-only, keep in the film's `lib/`: `L.clip.plate` (brass engraving), train lamps, `L.rig.cat`, `eyeSync`, `eyeKeep`, `mC_wet`, `girlSad`, `boySad`, `L.shade.cfg` and the `CHAR` regex, the paper-bird seal and wing table | |

Traps met on the cut 11 port:
- The engine shaded every character sprite through a wrapper; without `form` the port is flat and fails parity by ~5/255.
- The haze band and shafts sit at the end of the engine's draw (`shade.post`); call them last in the shot.
- Clip frames in `.fk_cache/clip_<id>/` start at `00001.jpg`; frame index 0 is that file.
- A take re-encoded 4:2:0 more than once darkens about 1.2/255 per pass; `filmkit.cut.seam` writes 4:4:4.
