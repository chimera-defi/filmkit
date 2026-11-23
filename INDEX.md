# Index: problem -> tool, recipe or skill

Start a film with [QUICKSTART.md](QUICKSTART.md). Paths are from this repo's root; "skill" means `~/.claude/skills/<name>`.

| problem | use |
|---|---|
| **start and plan** | |
| a new film dir that renders at once | `python3 -m filmkit new NAME [--seconds S] [--size 1920x1080] [--fps 30] [--kit PATH]` (template in `filmkit/template/`) |
| a film dir moved, or the kit checkout changed | `python3 -m filmkit repoint FILM [--kit PATH]` (rewrites the kit path in render.sh, review/strip.sh, audio/make.sh) |
| reuse art from another film | `python3 -m filmkit import SRC_MANIFEST FILM_DIR [ids ...] [--all]` (engine `ax, ay` -> `fx, fy`); `python3 -m filmkit.art SRC_MANIFEST --into FILM --shots SRC/shots` picks the ids the shot files name |
| code shared by the shots of one film | manifest `"libs": ["lib/film.js"]` (film-local, loaded after helpers, before shots) |
| see every layer of a shot built from code alone | `examples/code_only` (18 s, no art: sky, hills, lake, meadow, train, bird, particles, light, grade) |
| the order of work for a whole film | `recipes/cut9-method.md`; skill `code-animation` |
| an older film (own engine) moved onto the kit, proven unchanged | `recipes/port-old-film.md` (`filmkit.port`, `filmkit.art`, `review.same`); name map `docs/PORTING.md` |
| a small film that is 100 % code, one technique switched on at a time | `examples/layers` (flat -> parallax -> shading -> particles -> camera -> grade; has tests) |
| one timeline for picture, sound and validation | `filmkit/timeline.py` (`validate`, `cue`; `python3 -m filmkit.timeline T.json`) |
| camera, cuts, focus, depth and colour rules | skill `cinematic-grammar` |
| **generate** | |
| cheapest image/video model that passes our bench | `filmkit.gen.route.pick(kind, min_quality)`, `route.table(kind)`; data `filmkit/gen/models.json` |
| keyframes and video clips, cost-logged, never paid twice | `filmkit.gen.Gen` (`image`, `video`); costs in QUICKSTART and `docs/DESIGN.md` |
| sprite on flat magenta -> RGBA; plate top fade to open a farther layer | `filmkit.cut.key` (`key`, `fade_alpha`; `--spill 40` for a pink fringe) |
| pose sheet -> cells cut at a common scale and foot line | `python3 -m filmkit.cut.cells` (`--ref`, `--scale`, `--align`, `--tol`, `--spill`) |
| **motion** | |
| a wide that reads as a pan over one picture | camera layers by depth (1 : 2 : 4), `FK.camera`; skill `cinematic-grammar` |
| plates, sprites, tints, contact and cast shadows (`FK.castShadow`), a clip as a layer | `filmkit/canvas` (`docs/CANVAS.md`; `examples/canvas_demo` shows most of it) |
| breathing, blinks, sway, limbs | `FK.rig.*` in `filmkit/rig/rig.js` (small angles) |
| a cutout puppet from one sprite (ears on a head on a body), nod, flick, crank | helper `puppet` (`FK.puppet.part`, `.nod`, `.flick`, `.crank`, `.life`, `.lid`) |
| an animal breathing or an ear flicking inside a video clip; a point tracked on a clip | helper `clipfx` (`FK.clipfx.*`) |
| a bird along a path, dust, thrown paper | helper `flight` (`FK.bird`, `FK.dust`, `FK.scraps`) |
| a character that walks with planted feet; sniffs, head turns | `recipes/walk-cycle.md` (`cells` -> `FK.rig.walk(dist)` + `FK.rig.strips`) |
| a train, car or boat that a video model morphs | `recipes/rigid-vehicle.md` + helper `rigid` (`FK.rigid`: code in fitted perspective over an empty plate) |
| wheel spokes, a cycle driven by distance, wind on a plant | helper `wheel` (`FK.spokes`, `FK.cycle`, `FK.warp`) |
| a vehicle on a track, through a tunnel | helper `rail` (`FK.rail`) |
| card or paper becomes a bird | helper `fold` (`FK.fold`, `FK.bakeCycle`) |
| expression change on painted art | helper `face` (`FK.face.*`) |
| flat-lit sprites: form shadow, haze, light shafts, dapple | helper `look`; `FK.sprite(..., {form: FK.LIGHT.day})` shades any sprite, also inside `FK.bird` / `FK.cycle` |
| petals, motes (`{soft: true}`: glowing dots), splash | helper `particles`; water shimmer `FK.water` (core) |
| water plane: rings, splash crown, wake, a floating bird, glints | helper `water` (`FK.surf.*`) |
| rack focus | manifest `"blur"` + `FK.plate({blur})`, `FK.blurred` |
| faces, hands, fabric, animals where code reads fake | `Gen.video` clip played with `FK.clip`; `cut9-method.md` step 5 |
| a clip upscaled or sharpened at extraction; a bad stretch held or skipped | manifest clip `"vf"`; `FK.clip(..., {map})`, `P.n`, `FK.clipN` |
| a pose that jumps in one frame, or a take held on threes, inside a generated clip | `python3 -m filmkit.cut.seam IN OUT --between A B [--hard box]` (flow in-betweens; output 4:4:4); a detail the take dissolves: `--hold A --poly ... --track box` |
| the same, kept to one box of the frame (a head; the hand stays on threes) | `python3 -m filmkit.cut.tween` (`--scan` finds the stepped stretch, `--box`) |
| code owns the timing of a generated take (landing on a cue) | helper `clipfx`: `FK.clipfx.frame(g, id, t, {rate: 0, map})` |
| cut 10's own splash and train calls, for a film ported from it | helpers `splash` (`FK.splashes`), `vehicle` (`FK.vehicle`); new films use `water` and `rigid` |
| stills with camera moves and clips, cut by ffmpeg only (no canvas) | `filmkit.cut.render` + `filmkit/cut/camera.py` |
| motion on an interactive web page, not a film | `skills/code-animation/live-web-page.md` |
| **render, sound, finish** | |
| render in parallel chunks; stills and contact sheets | `filmkit/canvas/render.sh DIR out.mp4 [jobs] [scale]`; `node filmkit/canvas/render.js --still/--sheet` |
| a still or sheet with the camera held still (breathing evidence); one shot alone | `render.js ... --lock`; `--shot ID` |
| cue-locked sound effects, wind and river beds | `python3 -m filmkit.cut.audio timeline.json events.json out.wav` |
| film look (bloom, grain, vignette, grade) and audio mux | `filmkit/cut/finish.sh in.mp4 track.wav out.mp4` |
| **review** | |
| compare with a reference; timestamped strips; did the camera move | `filmkit.review.strip`, `filmkit/review/strip.sh`, `filmkit/review/camcheck.py` |
| three independent reviewers and a stop rule | `filmkit/review/README.md` (`review_tmpl.txt`, `reviewers.sh`) |
| one-frame pops (pose swaps) inside a shot; is every cut a cut | `python3 -m filmkit.review.pops VIDEO --timeline T [--box x,y,w,h --only ids]`; takes on threes: `--k 1.7 --floor 3 --near 0.2` |
| palette drift between shots; a character crop sheet | `python3 -m filmkit.review.continuity VIDEO --timeline T [--allow ids] [--crops c.json --sheet o.jpg] [--de 15]` |
| does each sound land on its cue | `python3 -m filmkit.review.cues EFFECTS.wav --timeline T [--swell ids]` |
| is this cut better than the last ones, judged blind | `python3 -m filmkit.review.blind SPEC --out DIR --reviewers a,b,c` (shuffled labels per judge, `KEY.json` kept apart) |
| did a port or a kit change move any pixel | `python3 -m filmkit.review.same A B --times 1,2 [--map new:old] [--tol 2]` |

Helpers are opt-in, by name in the project's `manifest.json`: `"helpers": ["look", "rail", "fold", "face", "particles", "flight",
"clipfx", "water", "rigid", "wheel", "puppet", "splash", "vehicle"]`; film-only code goes in `"libs": ["lib/x.js"]`. Moving a film from the cut 9/10 engine: [docs/PORTING.md](docs/PORTING.md).
What changed and when: [CHANGELOG.md](CHANGELOG.md).
